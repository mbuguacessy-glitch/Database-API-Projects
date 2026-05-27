from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=False)

Base = declarative_base()

# Product Model represents the products available in the shop, with fields for name, description, price, and stock quantity. The Order model represents customer orders, linking to a specific product and tracking the quantity ordered and total price. Both models include a created_at timestamp for record-keeping.


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    price = Column(Integer, nullable=False)
    stock = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    orders = relationship("Order", back_populates="product")

    def __repr__(self):
        return f"<Product id={self.id} name={self.name} price={self.price} stock={self.stock}>"

    # Order model represents customer orders, linking to a specific product and tracking the quantity ordered and total price. Both models include a created_at timestamp for record-keeping.


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, default=1)
    total_price = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    product = relationship("Product", back_populates="orders")


if __name__ == "__main__":
    print("Connecting to database...")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        print("Adding sample products...")
        product1 = Product(
            name="Laptop", description="A powerful laptop", price=1000, stock=10)
        product2 = Product(
            name="Smartphone", description="A sleek smartphone", price=500, stock=20)
        product3 = Product(
            name="Headphones", description="Noise-cancelling headphones", price=200, stock=15)
        product4 = Product(
            name="Smartwatch", description="A stylish smartwatch", price=300, stock=5)
        order1 = Order(product=product1, quantity=2, total_price=2000)
        order2 = Order(product=product2, quantity=1, total_price=500)
        order3 = Order(product=product3, quantity=1, total_price=200)
        order4 = Order(product=product4, quantity=1, total_price=300)
        order5 = Order(product=product1, quantity=1, total_price=1000)
        order6 = Order(product=product2, quantity=2, total_price=1000)
        session.add_all([product1, product2, product3, product4,
                        order1, order2, order3, order4, order5, order6])
        session.commit()
        print("Sample products added.")

        print("\n--- ORDERS ---")
    with Session(engine) as session:
        orders = session.query(Order).all()
        for o in orders:
            print(
                f"  Order {o.id} | Product: {o.product.name} | Qty: {o.quantity} | Total: {o.total_price}")

        print("\n--- MOST EXPENSIVE ORDER ---")
    with Session(engine) as session:
        order = session.query(Order).order_by(Order.total_price.desc()).first()
        product_name = order.product.name
        quantity = order.quantity
        total = order.total_price
    print(f"  Product: {product_name} | Qty: {quantity} | Total: {total}")

    print("\n--- UPDATE STOCK ---")
    with Session(engine) as session:
        product = session.query(Product).filter(
            Product.name == "Laptop").first()
        print(f"  Before: {product.name} stock={product.stock}")
        product.stock -= 3  # Sold 3 laptops
        session.commit()
        print(f"  After: {product.name} stock={product.stock}")
