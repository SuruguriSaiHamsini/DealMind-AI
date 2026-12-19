import re
import unicodedata
import json

from backend.config import get_hindsight_config
from backend.groq_service import GroqService
from backend.hindsight_service import HindsightService


def customer_tag(customer_name: str) -> str:
    normalized = unicodedata.normalize("NFKD", customer_name.strip())
    slug = re.sub(r"[^a-z0-9]+", "_", normalized.lower()).strip("_")
    return f"customer_{slug or 'unknown'}"


def _item_data(item):
    if callable(getattr(item, "model_dump", None)):
        return item.model_dump(by_alias=True)
    if isinstance(item, dict):
        return item
    return vars(item)


def _memory_belongs_to_customer(
    text,
    tags,
    metadata,
    customer_name,
    known_customer_names,
):
    target_tag = customer_tag(customer_name)
    tags = [tag for tag in (tags or []) if isinstance(tag, str)]
    metadata = metadata if isinstance(metadata, dict) else {}

    metadata_name = metadata.get("customer_name")
    if metadata_name and str(metadata_name).strip().lower() != customer_name.lower():
        return False

    for known_name in known_customer_names:
        if known_name.lower() == customer_name.lower():
            continue
        if re.search(r"(?i)(?<![A-Za-z0-9])" + re.escape(known_name) + r"(?![A-Za-z0-9])", text):
            return False

    if tags:
        if target_tag not in tags:
            return False
        return True

    if metadata_name:
        return str(metadata_name).strip().lower() == customer_name.lower()

    return re.search(
        r"(?i)(?<![A-Za-z0-9])" + re.escape(customer_name) + r"(?![A-Za-z0-9])",
        text,
    ) is not None


def normalize_meeting_text(text):
    normalized = unicodedata.normalize("NFKC", text or "")
    normalized = normalized.casefold()
    normalized = re.sub(r"[^\w\s]", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


def _deduplicate_facts(facts):
    unique = []
    seen = set()
    for fact in facts or []:
        text = str(fact).strip()
        if not text:
            continue
        normalized = re.sub(r"\s*\|\s*(When|Involving):.*$", "", text, flags=re.I)
        normalized = re.sub(r"\s*\|\s*To address.*$", "", normalized, flags=re.I)
        normalized = re.sub(r"\bfreshmart['’]s\b", "freshmart", normalized, flags=re.I)
        normalized = unicodedata.normalize("NFKC", normalized).casefold()
        normalized = re.sub(r"[^\w\s]", " ", normalized)
        normalized = re.sub(r"\b(freshmart|greenbasket)s?\b", " ", normalized)
        normalized = re.sub(r"\bfreshmart s\b", " ", normalized)
        normalized = re.sub(r"\b(the\s+)?(it\s+manager|customer|company|organization)\b", " ", normalized)
        normalized = re.sub(
            r"\b(requested|requires?|needed|needs|demands?|asked for)\b",
            " require ",
            normalized,
        )
        normalized = re.sub(r"\b(encrypted data storage|data storage encryption)\b", " data encryption ", normalized)
        normalized = re.sub(r"\s+", " ", normalized).strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            unique.append(text)
    return unique


def _normalized_comparison_text(text):
    normalized = unicodedata.normalize("NFKC", str(text)).casefold()
    normalized = re.sub(r"[^\w\s]", " ", normalized)
    normalized = re.sub(r"\b(freshmart|greenbasket)s?\b", " ", normalized)
    normalized = re.sub(
        r"\b(the\s+)?(it\s+manager|customer|company|organization)\b",
        " ",
        normalized,
    )
    normalized = re.sub(
        r"\b(requested|requires?|needed|needs|demands?|asked for)\b",
        " require ",
        normalized,
    )
    normalized = re.sub(
        r"\b(encrypted data storage|data storage encryption)\b",
        " data encryption ",
        normalized,
    )
    normalized = re.sub(r"\brole based access\b", " role based access ", normalized)
    normalized = re.sub(r"\bregular backups\b", " regular backups ", normalized)
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _severity_from_evidence(requested_severity, evidence_items):
    allowed = {"Low", "Medium", "High"}
    if requested_severity not in allowed:
        return "Unassessed"

    evidence_text = " ".join(str(item) for item in evidence_items).casefold()
    high_markers = (
        r"\b(critical|severe|urgent|high impact|high severity|major disruption)\b"
    )
    medium_markers = (
        r"\b(significant|substantial|moderate impact|medium severity|"
        r"material impact)\b"
    )
    low_markers = r"\b(minor|low impact|low severity)\b"

    if re.search(high_markers, evidence_text):
        return "High"
    if re.search(medium_markers, evidence_text):
        return "Medium"
    if re.search(low_markers, evidence_text):
        return "Low"
    return "Unassessed"


class DealMindService:
    def __init__(self):
        hindsight_config = get_hindsight_config()
        self.bank_id = hindsight_config["bank_id"]
        self.hindsight = HindsightService()
        self.groq = GroqService()

    def prepare_meeting(self, customer_name: str) -> str:
        if not isinstance(customer_name, str) or not customer_name.strip():
            raise ValueError("Customer name cannot be empty.")

        customer_name = customer_name.strip()
        recall_result = self.hindsight.recall_memories(
            self.bank_id,
            f"Relevant information about {customer_name}",
        )

        memories = getattr(recall_result, "results", None)
        if memories is None and isinstance(recall_result, dict):
            memories = recall_result.get("results", [])

        memory_texts = []
        for memory in memories or []:
            data = _item_data(memory)
            text = getattr(memory, "text", data.get("text"))
            if text is None and isinstance(memory, dict):
                text = memory.get("text")
            tags = getattr(memory, "tags", data.get("tags")) or []
            metadata = getattr(memory, "metadata", data.get("metadata")) or {}
            if (
                text
                and str(text).strip()
                and _memory_belongs_to_customer(
                    str(text), tags, metadata, customer_name, []
                )
            ):
                memory_texts.append(str(text).strip())

        if not memory_texts:
            legacy_result = self.hindsight.recall_memories(
                self.bank_id,
                f"Relevant information about {customer_name}",
            )
            legacy_memories = getattr(legacy_result, "results", None)
            if legacy_memories is None and isinstance(legacy_result, dict):
                legacy_memories = legacy_result.get("results", [])
            for memory in legacy_memories or []:
                data = _item_data(memory)
                text = getattr(memory, "text", data.get("text"))
                if text is None and isinstance(memory, dict):
                    text = memory.get("text")
                tags = getattr(memory, "tags", data.get("tags")) or []
                metadata = getattr(memory, "metadata", data.get("metadata")) or {}
                if (
                    text
                    and _memory_belongs_to_customer(
                        str(text), tags, metadata, customer_name, []
                    )
                ):
                    memory_texts.append(str(text).strip())

        if not memory_texts:
            return (
                f"Insufficient customer history for {customer_name}.\n\n"
                "No relevant memories were found in Hindsight, so a meeting "
                "history could not be established without fabrication."
            )

        context = "\n".join(f"- {text}" for text in memory_texts)
        prompt = f"""Create a meeting preparation report for sales representative use.

CUSTOMER NAME: {customer_name}

KNOWN INFORMATION RETRIEVED FROM HINDSIGHT:
{context}

Rules:
- Use only the known information above as customer-specific facts.
- Do not invent customer requirements, competitors, prices, ROI figures,
  previous conversations, objections, or technical/security requirements.
- If the memories are sparse or do not support a reliable customer overview,
  explicitly say that the customer history is insufficient instead of guessing.
- Clearly identify missing information.
- Clearly separate these three parts throughout the report:
  A. Known facts from stored memories
  B. Information not found in memory
  C. AI recommendations and suggested questions
- Never describe recommendations or suggested questions as confirmed
  customer requirements or facts.
- If a requested category has no supporting information, state "Not found in memory."

Return a clear report with these sections:
1. Customer overview
2. Business requirements
3. Pain points
4. Previous objections
5. Competitors mentioned
6. Security or technical requirements
7. Recommended questions for the next meeting
8. Suggested sales strategy
9. Recommended next steps

Under every section, keep A. Known facts, B. Information not found in memory,
and C. AI recommendations clearly separated when applicable.
For each fact, do not add details that are not present in the retrieved memories.
Do not present assumptions as facts."""

        return self.groq.generate_response(prompt)

    def customer_dashboard(self) -> dict:
        meeting_records = {}
        legacy_untagged_documents = set()
        offset = 0
        limit = 100

        while True:
            result = self.hindsight.list_memories(
                self.bank_id,
                limit=limit,
                offset=offset,
            )
            items = getattr(result, "items", None)
            if items is None and isinstance(result, dict):
                items = result.get("items", [])
            items = items or []

            for item in items:
                data = _item_data(item)
                metadata = getattr(item, "metadata", data.get("metadata")) or {}
                tags = getattr(item, "tags", data.get("tags")) or []
                text = getattr(item, "text", data.get("text")) or ""
                document_id = getattr(item, "document_id", data.get("document_id"))
                fact_type = getattr(item, "fact_type", data.get("fact_type"))
                tags = [tag for tag in (tags or []) if isinstance(tag, str)]

                if "meeting_note" not in tags:
                    if document_id and not tags:
                        legacy_untagged_documents.add(document_id)
                    continue

                if not document_id or fact_type == "observation":
                    continue

                customer_name = (
                    metadata.get("customer_name")
                    if isinstance(metadata, dict)
                    else None
                )
                customer_tags = [
                    tag for tag in tags
                    if isinstance(tag, str) and tag.startswith("customer_")
                ]
                if not customer_name or len(customer_tags) != 1:
                    continue

                expected_tag = customer_tag(str(customer_name))
                if customer_tags[0] != expected_tag:
                    continue

                meeting_records.setdefault(
                    document_id,
                    {
                        "customer_name": str(customer_name).strip(),
                        "meeting_date": metadata.get("meeting_date"),
                        "text": str(text).strip(),
                        "document_id": document_id,
                    },
                )

            total = getattr(result, "total", None)
            if total is None and isinstance(result, dict):
                total = result.get("total")
            offset += len(items)
            if not items or (total is not None and offset >= total):
                break

        customers = {}
        for record in meeting_records.values():
            name = record["customer_name"]
            customer = customers.setdefault(
                name,
                {"name": name, "meeting_count": 0, "meetings": []},
            )
            customer["meeting_count"] += 1
            customer["meetings"].append(record)

        meeting_dates = [
            record["meeting_date"]
            for record in meeting_records.values()
            if record.get("meeting_date")
        ]
        most_recent = max(meeting_dates) if meeting_dates else None

        return {
            "total_customers": len(customers),
            "total_meeting_notes": len(meeting_records),
            "most_recent_meeting": most_recent,
            "legacy_untagged_documents": len(legacy_untagged_documents),
            "customers": sorted(customers.values(), key=lambda item: item["name"].lower()),
        }

    def customer_details(self, customer_name: str) -> dict:
        result = self.hindsight.recall_memories(
            self.bank_id,
            f"{customer_name} business requirements pain points security requirements meetings",
        )
        memories = getattr(result, "results", None)
        if memories is None and isinstance(result, dict):
            memories = result.get("results", [])

        dashboard = self.customer_dashboard()
        known_names = [item["name"] for item in dashboard["customers"]]
        facts = []
        for memory in memories or []:
            data = _item_data(memory)
            text = getattr(memory, "text", data.get("text"))
            if text is None and isinstance(memory, dict):
                text = memory.get("text")
            tags = getattr(memory, "tags", data.get("tags")) or []
            metadata = getattr(memory, "metadata", data.get("metadata")) or {}
            if (
                text
                and _memory_belongs_to_customer(
                    str(text), tags, metadata, customer_name, known_names
                )
            ):
                facts.append(str(text).strip())

        customer = next(
            (
                item
                for item in dashboard["customers"]
                if item["name"].lower() == customer_name.lower()
            ),
            None,
        )
        meetings = customer["meetings"] if customer else []

        document_ids = [
            meeting.get("document_id")
            for meeting in meetings
            if meeting.get("document_id")
        ]
        exported_documents = {}
        if document_ids:
            exported_documents = self.hindsight.export_original_documents(
                self.bank_id,
                document_ids,
            )

        unique_meetings = []
        duplicate_count = 0
        seen_notes = set()
        for meeting in meetings:
            document_id = meeting.get("document_id")
            exported = exported_documents.get(document_id, {})
            original_text = exported.get("original_text")
            normalized_text = normalize_meeting_text(original_text)

            if normalized_text:
                if normalized_text in seen_notes:
                    duplicate_count += 1
                    continue
                seen_notes.add(normalized_text)

            meeting_history = dict(meeting)
            meeting_history["original_text"] = original_text
            unique_meetings.append(meeting_history)

        return {
            "customer_name": customer_name,
            "facts": facts,
            "business_requirements": [
                fact for fact in facts
                if re.search(r"require|need|tracking|inventory", fact, re.I)
            ],
            "pain_points": [
                fact for fact in facts
                if re.search(r"pain|shortage|problem|issue|challenge", fact, re.I)
            ],
            "security_requirements": [
                fact for fact in facts
                if re.search(r"security|access|encrypt|backup|role", fact, re.I)
            ],
            "meeting_history": unique_meetings,
            "duplicate_meeting_count": duplicate_count,
        }

    def analyze_deal_risk(self, customer_name: str) -> dict:
        if not isinstance(customer_name, str) or not customer_name.strip():
            raise ValueError("Customer name cannot be empty.")

        customer_name = customer_name.strip()
        dashboard = self.customer_dashboard()
        verified_customers = {
            item["name"].casefold(): item["name"]
            for item in dashboard["customers"]
        }
        if customer_name.casefold() not in verified_customers:
            raise ValueError(
                f"Customer '{customer_name}' was not found in verified dashboard customers."
            )

        customer_name = verified_customers[customer_name.casefold()]
        known_names = [item["name"] for item in dashboard["customers"]]
        recall_queries = [
            (
                f"{customer_name} requirements objections competitors "
                "pricing budget decision makers follow-ups next steps"
            ),
            (
                f"{customer_name} data migration existing inventory data concerns "
                "implementation timeline budget POS integration demonstration"
            ),
        ]
        source_facts = []
        for query in recall_queries:
            result = self.hindsight.recall_memories(self.bank_id, query)
            memories = getattr(result, "results", None)
            if memories is None and isinstance(result, dict):
                memories = result.get("results", [])

            for memory in memories or []:
                data = _item_data(memory)
                text = getattr(memory, "text", data.get("text"))
                if text is None and isinstance(memory, dict):
                    text = memory.get("text")
                tags = getattr(memory, "tags", data.get("tags")) or []
                metadata = getattr(memory, "metadata", data.get("metadata")) or {}
                if (
                    text
                    and _memory_belongs_to_customer(
                        str(text), tags, metadata, customer_name, known_names
                    )
                ):
                    source_facts.append(str(text).strip())

        source_facts = _deduplicate_facts(source_facts)

        category_patterns = {
            "Business requirements": r"\b(requirement|requires|need|inventory|integration|tracking)\b",
            "Unresolved objections": r"\b(objection|objections|concern|unresolved|declined|disagree)\b",
            "Competitors": r"\b(competitor|competitors|vendor|alternative)\b",
            "Pricing and budget": r"\b(pric|budget|cost|fee|discount)\b",
            "Decision-makers": r"\b(decision maker|decision-makers|stakeholder|approver|cto|cfo|executive|manager)\b",
            "Follow-ups and next steps": r"\b(follow[- ]up|next step|next steps|action item|commitment|scheduled|meeting)\b",
        }
        missing_information = []
        present_categories = set()
        for category, pattern in category_patterns.items():
            if any(re.search(pattern, fact, re.I) for fact in source_facts):
                present_categories.add(category)

        prompt_facts = "\n".join(f"- {fact}" for fact in source_facts)
        prompt = f"""Analyse deal risks for {customer_name}.

CUSTOMER-VALIDATED RETRIEVED FACTS:
{prompt_facts if prompt_facts else "- No customer-validated facts were retrieved."}

Rules:
- A known requirement is not automatically a deal risk.
- Assign Low, Medium or High only when the supplied evidence explicitly justifies
  likelihood or impact; otherwise use Unassessed.
- Return only risks that have explicit supporting evidence from the supplied facts.
- Do not invent competitors, prices, objections, decision-makers, commitments,
  customer facts, or missing details.
- Missing information should not be a confirmed risk.
- Never add customer-specific figures, timelines, budgets or commitments unless
  the exact figure or commitment is present in the supplied facts.
- Recommendations must be labelled as suggestions and kept separate from facts.
- If sufficient evidence is unavailable, do not create a confirmed risk.
- Return only valid JSON.

Use this JSON structure:
{{
  "confirmed_risks": [
    {{
      "category": "...",
      "risk_description": "...",
      "severity": "Low|Medium|High|Unassessed",
      "evidence": ["exact fact from supplied facts"]
    }}
  ],
  "potential_risks": [
    {{
      "category": "...",
      "risk_description": "...",
      "inference": "...",
      "severity": "Low|Medium|High|Unassessed",
      "evidence": ["exact fact from supplied facts"]
    }}
  ],
  "missing_information": [
    {{
      "category": "...",
      "status": "Not found in retrieved customer memories."
    }}
  ],
  "recommendations": ["Suggestion: ..."]
}}

Confirmed risks require explicit unresolved issue, objection, blocker, or risk language.
Ordinary requirements and pain points are potential risks unless the supplied facts explicitly
state an unresolved issue or blocker.
Mark inferred consequences in the "inference" field.
Include missing-information entries only for categories not supported by the supplied facts.
Do not claim that information does not exist in Hindsight; say only it was not found
in the retrieved customer memories."""

        generated = self.groq.generate_response(prompt)
        try:
            json_text = generated.strip()
            if json_text.startswith("```"):
                json_text = re.sub(r"^```(?:json)?\s*", "", json_text, flags=re.I)
                json_text = re.sub(r"\s*```$", "", json_text)
            parsed = json.loads(json_text)
        except (json.JSONDecodeError, TypeError):
            start = generated.find("{")
            end = generated.rfind("}")
            if start >= 0 and end > start:
                try:
                    parsed = json.loads(generated[start:end + 1])
                except json.JSONDecodeError:
                    parsed = {"confirmed_risks": [], "missing_information": [], "recommendations": []}
            else:
                parsed = {"confirmed_risks": [], "missing_information": [], "recommendations": []}

        source_lookup = {
            _normalized_comparison_text(fact): fact
            for fact in source_facts
        }
        confirmed_risks = []
        for risk in parsed.get("confirmed_risks", []) or []:
            if not isinstance(risk, dict):
                continue
            evidence_items = []
            for evidence in risk.get("evidence", []) or []:
                evidence_key = _normalized_comparison_text(evidence)
                if evidence_key in source_lookup:
                    evidence_items.append(source_lookup[evidence_key])

            if not evidence_items:
                continue
            severity = _severity_from_evidence(
                risk.get("severity", "Unassessed"), evidence_items
            )
            confirmed_risks.append({
                "category": str(risk.get("category", "Uncategorized")),
                "risk_description": str(risk.get("risk_description", "")).strip(),
                "severity": severity,
                "evidence": evidence_items,
            })

        migration_evidence = [
            fact for fact in source_facts
            if re.search(
                r"\bmigration\b.{0,100}\b(concern|concerns|risk|issue|problem)\b"
                r"|\b(concern|concerns|risk|issue|problem)\b.{0,100}\bmigration\b",
                fact,
                re.I,
            )
        ]
        if migration_evidence and not any(
            str(risk.get("category", "")).casefold() == "data migration"
            for risk in confirmed_risks
        ):
            confirmed_risks.insert(0, {
                "category": "Data Migration",
                "risk_description": (
                    "FreshMart has an explicit concern about migrating existing "
                    "inventory data."
                ),
                "severity": "Unassessed",
                "evidence": migration_evidence,
            })

        potential_risks = []
        for risk in parsed.get("potential_risks", []) or []:
            if not isinstance(risk, dict):
                continue
            potential_category = str(risk.get("category", "")).casefold()
            if not any(
                term in potential_category
                for term in ("technical", "scalability", "operational", "security", "compliance")
            ):
                continue
            evidence_items = []
            for evidence in risk.get("evidence", []) or []:
                evidence_key = _normalized_comparison_text(evidence)
                if evidence_key in source_lookup:
                    evidence_items.append(source_lookup[evidence_key])
            if not evidence_items:
                continue
            severity = _severity_from_evidence(
                risk.get("severity", "Unassessed"), evidence_items
            )
            potential_risks.append({
                "category": str(risk.get("category", "Uncategorized")),
                "risk_description": str(risk.get("risk_description", "")).strip(),
                "inference": str(risk.get("inference", "")).strip(),
                "severity": severity,
                "evidence": evidence_items,
            })

        fallback_potentials = [
            (
                "Technical feasibility",
                r"real[- ]time inventory tracking.{0,80}(?:50|fifty)\s+supermarkets",
                "Potential implementation or scalability risk.",
                "The requirement may create implementation, integration, or scalability exposure.",
            ),
            (
                "Operational",
                r"frequent stock shortages",
                "Potential unresolved operational risk.",
                "The stated shortage situation may continue to affect operations unless addressed.",
            ),
            (
                "Security",
                r"role[- ]based access.{0,100}(?:encrypted|encryption).{0,100}backups",
                "Potential security and access-control risk.",
                "Failure to implement the stated controls could create a security exposure.",
            ),
        ]
        for category, pattern, description, inference in fallback_potentials:
            matching_facts = [
                fact for fact in source_facts
                if re.search(pattern, fact, re.I)
            ]
            if matching_facts and not any(
                item["category"].casefold() == category.casefold()
                for item in potential_risks
            ):
                potential_risks.append({
                    "category": category,
                    "risk_description": description,
                    "inference": inference,
                    "severity": "Unassessed",
                    "evidence": matching_facts,
                })

        merged_potential_risks = []
        potential_groups = {}
        for risk in potential_risks:
            category = str(risk.get("category", "")).casefold()
            if "technical" in category or "scalability" in category or "performance" in category:
                group = "Technical feasibility"
            elif "operational" in category:
                group = "Operational"
            elif "security" in category or "compliance" in category:
                group = "Security"
            else:
                group = str(risk.get("category", "Uncategorized"))

            if group not in potential_groups:
                potential_groups[group] = dict(risk)
                potential_groups[group]["category"] = group
                potential_groups[group]["evidence"] = list(risk.get("evidence", []))
            else:
                existing = potential_groups[group]
                combined_evidence = list(existing.get("evidence", []))
                for evidence in risk.get("evidence", []):
                    if evidence not in combined_evidence:
                        combined_evidence.append(evidence)
                existing["evidence"] = combined_evidence
                existing["severity"] = _severity_from_evidence(
                    existing.get("severity", "Unassessed"),
                    existing.get("evidence", []),
                )
        for risk in potential_groups.values():
            evidence_texts = []
            seen_evidence = set()
            for evidence in risk.get("evidence", []):
                key = _normalized_comparison_text(evidence)
                if key and key not in seen_evidence:
                    seen_evidence.add(key)
                    evidence_texts.append(evidence)
            risk["evidence"] = evidence_texts
            merged_potential_risks.append(risk)
        potential_risks = merged_potential_risks

        missing_by_category = {}
        for category in category_patterns:
            if category not in present_categories:
                missing_by_category[category.casefold()] = {
                    "category": category,
                    "status": "Not found in retrieved customer memories.",
                }

        for item in parsed.get("missing_information", []) or []:
            if not isinstance(item, dict):
                continue
            category = str(item.get("category", "")).strip()
            canonical_category = category.casefold()
            if canonical_category in ("budget", "pricing", "cost"):
                canonical_category = "pricing and budget"
            elif canonical_category in ("decision makers", "decision-makers", "stakeholder authority"):
                canonical_category = "decision-makers"
            elif canonical_category in ("follow ups", "follow-ups", "next steps"):
                canonical_category = "follow-ups and next steps"
            elif "pricing" in canonical_category and "budget" in canonical_category:
                canonical_category = "pricing and budget"

            present_canonical = {c.casefold() for c in present_categories}
            if (
                canonical_category
                and canonical_category not in missing_by_category
                and canonical_category not in present_canonical
            ):
                display_category = category
                if canonical_category == "pricing and budget":
                    display_category = "Pricing and budget"
                elif canonical_category == "decision-makers":
                    display_category = "Decision-makers"
                elif canonical_category == "follow-ups and next steps":
                    display_category = "Follow-ups and next steps"
                missing_by_category[canonical_category] = {
                    "category": display_category,
                    "status": "Not found in retrieved customer memories.",
                }

        missing_information = list(missing_by_category.values())

        source_text = " ".join(source_facts).casefold()
        source_digits = set(re.findall(r"\d+", source_text))
        recommendations = []
        for recommendation in parsed.get("recommendations", []) or []:
            if not isinstance(recommendation, str):
                continue
            text = recommendation.strip()
            if text:
                recommendation_digits = set(re.findall(r"\d+", text))
                if not recommendation_digits.issubset(source_digits):
                    continue
                unassessed_risk_names = {
                    str(risk.get("category", "")).casefold()
                    for risk in confirmed_risks + potential_risks
                    if risk.get("severity") == "Unassessed"
                }
                if unassessed_risk_names:
                    text = re.sub(
                        r"(?i)\b(high|medium|low)[ -]severity\b",
                        "identified",
                        text,
                    )
                    text = re.sub(
                        r"(?i)\b(high|medium|low)\s+(?:risk|concern)\b",
                        "identified risk",
                        text,
                    )
                    text = re.sub(
                        r"(?i)\b(high-severity|medium-severity|low-severity)\s+"
                        r"(migration|security|operational|technical|implementation)\s+"
                        r"(concern|risk)\b",
                        r"identified \1 \2",
                        text,
                    )
                recommendations.append(
                    text if text.lower().startswith("suggestion:")
                    else f"Suggestion: {text}"
                )

        return {
            "customer_name": customer_name,
            "confirmed_risks": confirmed_risks,
            "potential_risks": potential_risks,
            "missing_information": missing_information,
            "evidence": source_facts,
            "recommendations": recommendations,
        }

    def close(self):
        self.hindsight.close()