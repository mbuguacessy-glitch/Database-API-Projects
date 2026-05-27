from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from shop_models import Product, Order, engine

app = FastAPI(title="Shop API",
              description="API for managing products and orders in a shop", version="1.0")


class ProductCreate(BaseModel):
    name: str
    description: str = None
    price: int
    stock: int = 0


class OrderCreate(BaseModel):
    product_id: int
    quantity: int


@app.get("/products")
def list_products():
    with Session(engine) as session:
        products = session.query(Product).all()
        return [
            {"id": p.id, "name": p.name, "price": p.price, "stock": p.stock}
            for p in products
        ]


@app.get("/products/{product_id}")
def get_product(product_id: int):
    """Get one product with all its orders."""
    with Session(engine) as session:
        product = session.query(Product).filter(
            Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product


@app.get("/orders")
def list_orders():
    with Session(engine) as session:
        orders = session.query(Order).all()
        return [
            {
                "id": o.id,
                "product_name": o.product.name,
                "quantity": o.quantity,
                "total_price": o.total_price
            }
            for o in orders
        ]


@app.post("/products")
def create_product(product: ProductCreate):
    """Create a new product with name, description, price and stock."""
    with Session(engine) as session:
        new_product = Product(
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock
        )
        session.add(new_product)
        session.commit()
        return new_product


@app.post("/orders")
def create_order(order: OrderCreate):
    """Place an order and most importantly deduct stock from the product. If not enough stock, return error 400."""
    with Session(engine) as session:
        product = session.query(Product).filter(
            Product.id == order.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        if product.stock < order.quantity:
            raise HTTPException(
                status_code=400, detail="Not enough stock available")

        new_order = Order(
            product_id=order.product_id,
            quantity=order.quantity,
            total_price=product.price * order.quantity
        )
        product.stock -= order.quantity  # Update stock
        session.add(new_order)
        session.commit()
        return new_order


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    """Delete a product by id and all its orders."""
    with Session(engine) as session:
        product = session.query(Product).filter(
            Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        # Delete all orders associated with this product
        session.query(Order).filter(
            Order.product_id == product_id).delete()
        session.delete(product)
        session.commit()
        return {"detail": "Product deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
