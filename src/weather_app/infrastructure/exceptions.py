class InfrastructureError(Exception):
    pass


class PersistenceError(InfrastructureError):
    pass


class CacheError(InfrastructureError):
    pass
