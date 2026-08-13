from abc import ABC, abstractmethod


class BaseGraphAdapter(ABC):

    @abstractmethod
    def verify_connection(self):
        pass

    @abstractmethod
    def execute_query(self, query, parameters=None):
        pass

    @abstractmethod
    def close(self):
        pass