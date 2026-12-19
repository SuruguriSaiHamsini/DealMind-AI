import re
import io
import json
import zipfile

from hindsight_client import Hindsight

from backend.config import get_hindsight_config


def _safe_exception_detail(exc):
    details = [type(exc).__name__]

    status_code = getattr(exc, "status_code", None)
    if status_code is None:
        response = getattr(exc, "response", None)
        status_code = getattr(response, "status_code", None)

    if status_code is not None:
        details.append(f"status={status_code}")

    code = getattr(exc, "code", None)
    if code is not None:
        code_text = str(code)
        if len(code_text) <= 64:
            details.append(f"code={code_text}")

    message = str(exc).strip()
    message = re.sub(
        r"(?i)(authorization|api[_ -]?key|token|secret)[\"']?\s*[:=]\s*[\"']?[^\s,;\"']+",
        r"\1=[REDACTED]",
        message,
    )
    message = re.sub(
        r"(?i)(bearer\s+)[A-Za-z0-9._-]+",
        r"\1[REDACTED]",
        message,
    )

    if message:
        details.append(f"message={message[:500]}")

    return ", ".join(details)


class HindsightServiceError(RuntimeError):
    def __init__(self, message, exc=None):
        if exc is None:
            super().__init__(message)
        else:
            super().__init__(f"{message} ({_safe_exception_detail(exc)})")


class HindsightService:
    def __init__(self):
        config = get_hindsight_config()
        try:
            self._client = Hindsight(
                base_url=config["base_url"],
                api_key=config["api_key"],
            )
        except Exception as exc:
            raise HindsightServiceError(
                "Could not initialize Hindsight.", exc
            ) from exc

    def test_connection(self, bank_id: str) -> bool:
        try:
            self._client.recall(bank_id=bank_id, query="Connection test")
            return True
        except Exception as exc:
            raise HindsightServiceError(
                "Hindsight connection test failed.",
                exc,
            ) from exc

    def store_memory(
        self,
        bank_id: str,
        content: str,
        *,
        tags=None,
        metadata=None,
        document_id=None,
        timestamp=None,
        context=None,
    ):
        try:
            response = self._client.retain(
                bank_id=bank_id,
                content=content,
                tags=tags,
                metadata=metadata,
                document_id=document_id,
                timestamp=timestamp,
                context=context,
            )
        except Exception as exc:
            raise HindsightServiceError(
                "Hindsight retain failed.",
                exc,
            ) from exc

        response_data = (
            response.model_dump(by_alias=True)
            if callable(getattr(response, "model_dump", None))
            else {}
        )
        success = getattr(response, "success", response_data.get("success"))
        returned_bank_id = getattr(
            response, "bank_id", response_data.get("bank_id")
        )
        items_count = getattr(
            response, "items_count", response_data.get("items_count")
        )
        is_async = getattr(
            response,
            "var_async",
            response_data.get("async"),
        )

        if success is None:
            raise HindsightServiceError(
                "Hindsight did not return storage success confirmation."
            )
        if success is False:
            raise HindsightServiceError(
                "Hindsight explicitly reported that storage failed."
            )
        if returned_bank_id != bank_id:
            raise HindsightServiceError(
                "Hindsight returned confirmation for an unexpected memory bank."
            )
        if not isinstance(items_count, int) or items_count < 1:
            raise HindsightServiceError(
                "Hindsight did not confirm that any memory items were stored."
            )

        # Read and validate the async field even though synchronous retain is
        # used here; a missing SDK field should be treated as an invalid response.
        if not isinstance(is_async, bool):
            raise HindsightServiceError(
                "Hindsight did not return async-processing status."
            )

        return response

    def list_memories(
        self,
        bank_id: str,
        *,
        tags=None,
        tags_match=None,
        limit=100,
        offset=0,
    ):
        try:
            return self._client.list_memories(
                bank_id=bank_id,
                tags=tags,
                tags_match=tags_match,
                limit=limit,
                offset=offset,
            )
        except Exception as exc:
            raise HindsightServiceError(
                "Hindsight memory listing failed.",
                exc,
            ) from exc

    def export_original_documents(self, bank_id: str, document_ids):
        if not document_ids:
            return {}

        unique_ids = list(dict.fromkeys(document_ids))
        try:
            archive = self._client.export_documents(
                bank_id=bank_id,
                document_ids=unique_ids,
                include_observations=False,
                include_knowledge_base=False,
            )
        except Exception as exc:
            raise HindsightServiceError(
                "Hindsight document export failed.",
                exc,
            ) from exc

        try:
            with zipfile.ZipFile(io.BytesIO(archive)) as export_zip:
                exported = {}
                for filename in export_zip.namelist():
                    if not filename.startswith("documents/") or not filename.endswith(".json"):
                        continue
                    try:
                        document = json.loads(export_zip.read(filename).decode("utf-8"))
                    except (UnicodeDecodeError, json.JSONDecodeError):
                        continue

                    document_id = document.get("id")
                    original_text = document.get("original_text")
                    if document_id in unique_ids and isinstance(original_text, str):
                        exported[document_id] = {
                            "original_text": original_text,
                            "metadata": document.get("retain_params", {}).get("metadata")
                            or document.get("document_metadata")
                            or {},
                            "tags": document.get("tags") or [],
                            "content_hash": document.get("content_hash"),
                        }
                return exported
        except (zipfile.BadZipFile, OSError) as exc:
            raise HindsightServiceError(
                "Hindsight document export archive could not be parsed.",
                exc,
            ) from exc

    def recall_memories(
        self,
        bank_id: str,
        query: str,
        *,
        tags=None,
        tags_match=None,
    ):
        try:
            return self._client.recall(
                bank_id=bank_id,
                query=query,
                tags=tags,
                tags_match=tags_match,
            )
        except Exception as exc:
            raise HindsightServiceError(
                "Hindsight recall failed.",
                exc,
            ) from exc

    def close(self):
        close = getattr(self._client, "close", None)
        if callable(close):
            close()