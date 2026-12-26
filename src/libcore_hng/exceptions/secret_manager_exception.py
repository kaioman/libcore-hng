from libcore_hng.exceptions.crypto_exception import CryptoException

class SecretManagerException(CryptoException):
    """
    Secret Managerへのアクセス失敗を表す例外

    CryptoExceptionを継承し、既存の復号処理がこの例外を補足できる
    後方互換性を維持する
    """
    pass