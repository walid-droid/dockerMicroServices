from flask import Blueprint, jsonify, request
from backend import data

api = Blueprint("api", __name__)

@api.get("/products")
def list_products():
    return jsonify(data.get_products())

@api.get("/products/<int:product_id>")
def list_specific_product(product_id):
    product = data.get_product_by_id(product_id)
    if product is None:
        return jsonify({"error":"no product found "}),404
    return jsonify(product)

@api.delete("/products/<int:product_id>")
def delete_product(product_id):
    deleted = data.delete_product(product_id)
    if not deleted:
        return jsonify({"error":"no product found  or deleted "}),404
    else:
        return jsonify({"success": "product has been deleted"})

@api.post("/products")
def create_product():
    body = request.get_json(silent=True)
    if not body or "name" not in body or "price" not in body or "stock" not in body:
        return jsonify({"error":"u gotta fill all feilds"}),400
    product = data.create_product(
        name=body["name"],
        price=body["price"],
        stock=body["stock"]
    )
    return jsonify(product), 201


@api.patch("/products/<int:product_id>")
def change_product(product_id):
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error":"json body reqired"}),400

    name = body.get("name")
    price = body.get("price")
    stock = body.get("stock")

    product = data.update_product(product_id, name,price,stock)
    if product is None:
        return jsonify({"error":"product not found"}),404

    return jsonify(product)