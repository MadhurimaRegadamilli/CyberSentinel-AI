from types import SimpleNamespace

from backend.services.hindsight_service import HindsightService


def test_recall_is_strictly_scoped_to_our_employee_feedback(monkeypatch):
    class FakeClient:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def recall(self, **kwargs):
            self.kwargs = kwargs
            return SimpleNamespace(
                results=[
                    SimpleNamespace(
                        id="owned",
                        text="Synthetic analyst feedback",
                        type="experience",
                        occurred_start=None,
                        metadata={
                            "source": "CyberSentinel analyst feedback",
                            "employee": "Avery Chen",
                        },
                    ),
                    SimpleNamespace(
                        id="unrelated",
                        text="Must not reach the application",
                        type="experience",
                        occurred_start=None,
                        metadata={"source": "other application"},
                    ),
                ]
            )

    client = FakeClient()
    service = HindsightService()
    monkeypatch.setattr(service, "_client", lambda: client)

    result = service.recall("prior login evidence", "Avery Chen")

    assert [item["id"] for item in result] == ["owned"]
    assert client.kwargs["tags"] == ["app:cybersentinel-ai", "employee:avery-chen"]
    assert client.kwargs["tags_match"] == "all_strict"
