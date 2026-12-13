from typing import Optional

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

# echo=True prints every SQL statement SQLAlchemy runs
engine = create_engine("sqlite:///product_catalog.db", echo=True)


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(255))  # can be NULL

    def __repr__(self) -> str:
        return f"Category(id={self.id}, name='{self.name}')"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    in_stock: Mapped[bool] = mapped_column(default=True)
    # just the name as text for now, real foreign keys come in the Relationships lesson
    category_name: Mapped[str] = mapped_column(String(100))

    def __repr__(self) -> str:
        stock = "in stock" if self.in_stock else "out of stock"
        return f"Product(id={self.id}, name='{self.name}', price=${self.price:.2f}, {stock})"


# start fresh each run so the data doesn't get added twice
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session(engine) as session:
    categories = [
        Category(name="Electronics", description="Gadgets and accessories"),
        Category(name="Kitchen", description="Cooking and dining"),
        Category(name="Books"),  # description is optional
    ]
    session.add_all(categories)

    products = [
        Product(name="Wireless Earbuds", price=79.99, category_name="Electronics"),
        Product(name="USB-C Cable", price=12.99, category_name="Electronics"),
        Product(name="Smart Watch", price=199.99, in_stock=False, category_name="Electronics"),
        Product(name="Chef's Knife", price=45.00, category_name="Kitchen"),
        Product(name="Cast Iron Skillet", price=34.50, in_stock=False, category_name="Kitchen"),
        Product(name="Python Crash Course", price=29.99, category_name="Books"),
        Product(name="Clean Code", price=52.00, category_name="Books"),
    ]
    session.add_all(products)
    session.commit()

# turn off the SQL printing so the results are easy to read
engine.echo = False

with Session(engine) as session:
    print("\n=== All Categories ===")
    for category in session.query(Category).all():
        print(f"  {category} - {category.description or 'No description'}")

    print("\n=== Products In Stock ===")
    for product in session.query(Product).filter_by(in_stock=True).all():
        print(f"  {product}")

    # filter_by only does "equals", so a comparison like < uses filter() instead
    print("\n=== Products Under $50 ===")
    for product in session.query(Product).filter(Product.price < 50).all():
        print(f"  {product}")
