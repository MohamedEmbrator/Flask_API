from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///datasource.db"
db = SQLAlchemy(app)
api = Api(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)

    def __init__(self, title: str, description: str, price: float):
        self.title = title
        self.description = description
        self.price = price

    def __repr__(self):
        return f"Product(id={self.id}, title={self.title}, price={self.price})"


product_args = reqparse.RequestParser()
product_args.add_argument("title", type=str, required=True, help="Title is Required")
product_args.add_argument(
    "description", type=str, required=True, help="Description is Required"
)
product_args.add_argument("price", type=float, required=True, help="Price is Required")
product_fields = {
    "id": fields.Integer,
    "title": fields.String,
    "description": fields.String,
    "price": fields.Float,
}


class Products(Resource):
    @marshal_with(product_fields)
    def post(self):
        body = product_args.parse_args()
        product = Product(
            title=body["title"], description=body["description"], price=body["price"]
        )
        db.session.add(product)
        db.session.commit()

        return product, 201

    @marshal_with(product_fields)
    def get(self):
        products = Product.query.all()
        return products


class SingleProduct(Resource):
    @marshal_with(product_fields)
    def get(self, product_id):
        product = Product.query.filter_by(id=product_id).first()
        if not product:
            abort(404)
        return product

    @marshal_with(product_fields)
    def put(self, product_id):
        body = product_args.parse_args()
        product = Product.query.filter_by(id=product_id).first()
        if not product:
            abort(404)

        product.title = body["title"]
        product.description = body["description"]
        product.price = body["price"]
        db.session.commit()

        return product

    def delete(self, product_id):
        product = Product.query.filter_by(id=product_id).first()
        if not product:
            abort(404)
        db.session.delete(product)
        db.session.commit()
        return {"message": "Product deleted"}


@app.get("/api/home")
def home():
    return {"message": "Flask API"}


api.add_resource(Products, "/api/products")
api.add_resource(SingleProduct, "/api/products/<int:product_id>")

if __name__ == "__main__":
    app.run(debug=True)
