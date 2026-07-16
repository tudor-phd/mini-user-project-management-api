"""Repository layer: the only place that talks to the database directly.

Repositories encapsulate persistence logic (queries, inserts, deletes) and
return ORM objects. Services build on top of them to implement business rules.
This separation keeps SQL concerns out of the HTTP and business layers.
"""
