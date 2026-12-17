from flask import Blueprint, jsonify, request
from backend import data


api = Blueprint("api", __name__)

@api.get("/")
def list_product():
    return jsonify(data.get_sales())

@api.get("/<int:sale_id>")
def list_specific_sale(sale_id):
    sale = data.get_sale_by_id(sale_id)
    if sale is None:
        return jsonify({"error":"no sale found "}),404
    return jsonify(sale)

@api.delete("/<int:sale_id>")
def delete_sale(sale_id):
    deleted = data.delete_sale(sale_id)
    if not deleted:
        return jsonify({"error":"no sale found  or deleted "}),404
    else:
        return jsonify({"success": "sale has been deleted"})

@api.post("/")
def create_sale():
    body = request.get_json(silent=True)
    if not body or "product_id" not in body or "quantity" not in body or "unit_price" not in body:
        return jsonify({"error":"u gotta fill all feilds"}),400
    sale = data.create_sale(
        product_id=body["product_id"],
        quantity=body["quantity"],
        unit_price=body["unit_price"],

    )
    return jsonify(sale), 201


@api.patch("/<int:sale_id>")
def change_sale(sale_id):
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error":"json body reqired"}),400

    product_id = body.get("product_id")
    quantity = body.get("quantity")
    unit_price = body.get("unit_price")

    sale = data.update_sale(sale_id,product_id, quantity, unit_price)
    if sale is None:
        return jsonify({"error":"sale not found"}),404

    return jsonify(sale)