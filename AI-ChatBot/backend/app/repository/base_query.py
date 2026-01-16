from typing import Any, Optional, Type
from sqlmodel import SQLModel
from uuid import UUID

class BaseQuery:
    """
    This is the base query class that provides common database query methods.
    """

    def __init__(self, session):
        self.session = session

    def save(self, obj : Any):
        """
        Save an object to the database.
        """
        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    # def get_by_id(self, model: Type[SQLModel], id: UUID):
    #     """
    #     Retrieve an object by its ID.
    #     """
    #     return self.session.get(model, id)

    # Update Object
    def update(self, obj : Any, data : dict):
        """
        Update an object in the database.
        """
        if not isinstance(data, dict):
            data = data.dict(exclude_unset=True)

        for key, value in data.items():
            setattr(obj, key, value)

        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    # Delete Object
    def delete(self, obj : Any):
        """
        Delete an object from the database.
        """
        self.session.delete(obj)
        self.session.commit()
