import pytest
import libcore_hng.configs.gcp as app_gcp
import libcore_hng.utils.secret_manager as secret_manager
from types import SimpleNamespace
from libcore_hng.configs.gcp import GcpConfig
from libcore_hng.exceptions import SecretManagerException

def test_get_secret_returns_bytes_for_requested_project_and_version(monkeypatch):
    """
    シークレットマネージャから指定されたプロジェクトと
    バージョンのシークレットを取得し、バイト列として返すことを確認するテスト。
    """
    monkeypatch.setattr(app_gcp, "gcp_config", None)
    monkeypatch.setenv("GCP_PROJECT_ID", "env-project")

    requests = []

    class Client:
        def access_secret_version(self, request):
            requests.append(request["name"])
            return SimpleNamespace(
                payload=SimpleNamespace(data=b'{"token":"test"}')
            )

    monkeypatch.setattr(
        secret_manager.secretmanager,
        "SecretManagerServiceClient",
        lambda: Client(),
    )

    result = secret_manager.get_secret(
        "app-secret",
        version="7",
        project_id="explicit-project",
    )

    assert result == b'{"token":"test"}'
    assert requests == [
        "projects/explicit-project/secrets/app-secret/versions/7"
    ]

def test_get_secret_wraps_adc_access_error(monkeypatch):
    """
    シークレットマネージャからのアクセス中に発生したエラーを
    SecretManagerExceptionでラップして返すことを確認するテスト。
    """
    monkeypatch.setattr(app_gcp, "gcp_config", None)
    monkeypatch.setenv("GCP_PROJECT_ID", "test-project")

    class Client:
        def access_secret_version(self, request):
            raise RuntimeError("sensitive response details")

    monkeypatch.setattr(
        secret_manager.secretmanager,
        "SecretManagerServiceClient",
        lambda: Client(),
    )
    
    with pytest.raises(SecretManagerException) as exc_info:
        secret_manager.get_secret("app-secret")

    assert "sensitive response details" not in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)

def test_get_secret_uses_custom_wif_and_forwards_version(monkeypatch):
    """
    シークレットマネージャからのシークレット取得時に、カスタムWIFフローを使用し、
    指定されたバージョンを正しく転送することを確認するテスト。
    """
    config = GcpConfig(
        use_custom_wif_flow=True,
        project_id="test-project",
        project_number="123456",
    )
    monkeypatch.setattr(app_gcp, "gcp_config", config)
    monkeypatch.delenv("GCP_PROJECT_ID", raising=False)

    calls = []

    def fake_get_secret_with_wif(*args):
        calls.append(args)
        return b"wif-secret"

    monkeypatch.setattr(
        secret_manager,
        "_get_secret_with_wif",
        fake_get_secret_with_wif,
    )

    result = secret_manager.get_secret("app-secret", version="9")

    assert result == b"wif-secret"
    assert calls[0][0] == "app-secret"
    assert calls[0][-2:] == ("9", "test-project")

def test_get_secret_with_wif_returns_bytes(monkeypatch):
    """
    カスタムWIFフローを使用してシークレットマネージャからシークレットを取得し、
    バイト列として返すことを確認するテスト。
    """
    responses = iter([
        {"access_token": "federated-token"},
        {"accessToken": "service-account-token"},
    ])
    post_calls = []

    class Response:
        def __init__(self, body):
            self.body = body

        def raise_for_status(self):
            pass

        def json(self):
            return self.body

    def fake_post(url, **kwargs):
        post_calls.append((url, kwargs))
        return Response(next(responses))

    monkeypatch.setattr(
        secret_manager,
        "_generate_subject_token",
        lambda *args: "subject-token",
    )
    monkeypatch.setattr(secret_manager.requests, "post", fake_post)

    client = object()
    monkeypatch.setattr(
        secret_manager.secretmanager,
        "SecretManagerServiceClient",
        lambda **kwargs: client,
    )

    access_calls = []

    def fake_access(client_args, secret_id, version, project_id):
        access_calls.append((client_args, secret_id, version, project_id))
        return b"wif-secret"

    monkeypatch.setattr(
        secret_manager,
        "_access_secret_version",
        fake_access,
    )

    result = secret_manager._get_secret_with_wif(
        "app-secret",
        "123456",
        "pool",
        "provider",
        "service-account@example.com",
        "https://issuer.example",
        "key.pem",
        "https://sts.example",
        "grant-type",
        "requested-token-type",
        "scope",
        "subject-token-type",
        "https://iam.example",
        "key-id",
        version="5",
        project_id="secret-project",
    )

    assert result == b"wif-secret"
    assert len(post_calls) == 2
    assert access_calls == [
        (client, "app-secret", "5", "secret-project")
    ]

def test_get_secret_with_wif_wraps_exchange_error(monkeypatch):
    """
    カスタムWIFフローでのシークレット取得中に発生したエラーを
    SecretManagerExceptionでラップして返すことを確認するテスト。
    """
    monkeypatch.setattr(
        secret_manager,
        "_generate_subject_token",
        lambda *args: "subject-token",
    )
    
    def fail_post(*args, **kwargs):
        raise RuntimeError("sensitive response details")

    monkeypatch.setattr(secret_manager.requests, "post", fail_post)

    with pytest.raises(SecretManagerException) as exc_info:
        secret_manager._get_secret_with_wif(
            "app-secret",
            "123456",
            "pool",
            "provider",
            "service-account@example.com",
            "https://issuer.example",
            "key.pem",
            "https://sts.example",
            "grant-type",
            "requested-token-type",
            "scope",
            "subject-token-type",
            "https://iam.example",
            "key-id",
        )

    assert "sensitive response details" not in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)

def test_get_gcp_secret_key_returns_latest_version(monkeypatch):
    """
    GCPのシークレットマネージャから、指定されたプロジェクトと環境に応じた
    シークレットキーを取得し、バイト列として返すことを確認する
    """
    monkeypatch.setenv("GCP_PROJECT_ID", "test-project")
    monkeypatch.setenv("GCP_SECRET_NAME", "decryption-key")
    monkeypatch.setenv("APP_ENV", "prod")

    for name in (
        "GCP_PROJECT_NUMBER",
        "GCP_WIF_POOL_ID",
        "GCP_WIF_PROVIDER_ID",
        "GCP_WIF_ISSUER",
        "GCP_WIF_KID",
    ):
        monkeypatch.delenv(name, raising=False)

    monkeypatch.setattr(
        secret_manager.secretmanager,
        "SecretManagerServiceClient",
        lambda: object(),
    )

    calls = []

    def fake_access(client, secret_id, version, project_id):
        calls.append((secret_id, version, project_id))
        return b"decryption-key"

    monkeypatch.setattr(
        secret_manager,
        "_access_secret_version",
        fake_access,
    )

    result = secret_manager._get_gcp_secret_key(GcpConfig())

    assert result == b"decryption-key"
    assert calls == [
        ("decryption-key-prod", "latest", "test-project")
    ]
