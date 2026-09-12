import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const API = "http://127.0.0.1:8000";

  const emptyForm = {
    id: "",
    name: "",
    description: "",
    price: "",
    quantity: "",
  };

  const [products, setProducts] = useState([]);
  const [formData, setFormData] = useState(emptyForm);
  const [isEditing, setIsEditing] = useState(false);

  // ---------------- GET ----------------
  const loadProducts = async () => {
  try {
    const res = await fetch(`${API}/products`);

    console.log("Status:", res.status);

    if (!res.ok) {
      throw new Error(`HTTP error: ${res.status}`);
    }

    const data = await res.json();

    console.log("Products:", data);

    setProducts(data);
  } catch (err) {
    console.error("FETCH ERROR:", err);
  }
};

  useEffect(() => {
    loadProducts();
  }, []);

  // ---------------- INPUT ----------------
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  // ---------------- POST ----------------
  const addProduct = async () => {
    await fetch(`${API}/product`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        id: Number(formData.id),
        name: formData.name,
        description: formData.description,
        price: Number(formData.price),
        quantity: Number(formData.quantity),
      }),
    });

    setFormData(emptyForm);
    loadProducts();
  };

  // ---------------- EDIT ----------------
  const editProduct = (product) => {
    setFormData({
      id: product.id,
      name: product.name,
      description: product.description,
      price: product.price,
      quantity: product.quantity,
    });

    setIsEditing(true);
  };

  // ---------------- PUT ----------------
  const updateProduct = async () => {
    await fetch(`${API}/product?id=${formData.id}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        id: Number(formData.id),
        name: formData.name,
        description: formData.description,
        price: Number(formData.price),
        quantity: Number(formData.quantity),
      }),
    });

    setFormData(emptyForm);
    setIsEditing(false);
    loadProducts();
  };

  // ---------------- DELETE ----------------
  const deleteProduct = async (id) => {
    await fetch(`${API}/product?id=${id}`, {
      method: "DELETE",
    });

    loadProducts();
  };

  return (
    <div className="app">
      <header className="navbar">
        <h2>📦 Product Manager</h2>

        <button className="refresh" onClick={loadProducts}>
          Refresh
        </button>
      </header>

      <div className="container">
        <div className="left">
          <div className="badge">
            Total Products : {products.length}
          </div>

          <div className="card">
            <h3>{isEditing ? "Update Product" : "Add Product"}</h3>

            <div className="form">
              <input
                type="number"
                name="id"
                placeholder="ID"
                value={formData.id}
                onChange={handleChange}
                disabled={isEditing}
              />

              <input
                type="text"
                name="name"
                placeholder="Name"
                value={formData.name}
                onChange={handleChange}
              />

              <input
                type="text"
                name="description"
                placeholder="Description"
                value={formData.description}
                onChange={handleChange}
              />

              <input
                type="number"
                name="price"
                placeholder="Price"
                value={formData.price}
                onChange={handleChange}
              />

              <input
                type="number"
                name="quantity"
                placeholder="Quantity"
                value={formData.quantity}
                onChange={handleChange}
              />
            </div>

            {isEditing ? (
              <div style={{ display: "flex", gap: "10px" }}>
                <button className="addBtn" onClick={updateProduct}>
                  Update
                </button>

                <button
                  className="refresh"
                  onClick={() => {
                    setFormData(emptyForm);
                    setIsEditing(false);
                  }}
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button className="addBtn" onClick={addProduct}>
                Add Product
              </button>
            )}
          </div>

          <div className="card">
            <h3>Products</h3>

            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>NAME</th>
                  <th>DESCRIPTION</th>
                  <th>PRICE</th>
                  <th>QTY</th>
                  <th>ACTIONS</th>
                </tr>
              </thead>

              <tbody>
                {products.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="empty">
                      No products found.
                    </td>
                  </tr>
                ) : (
                  products.map((product) => (
                    <tr key={product.id}>
                      <td>{product.id}</td>
                      <td>{product.name}</td>
                      <td>{product.description}</td>
                      <td>₹ {product.price}</td>
                      <td>{product.quantity}</td>

                      <td>
                        <div className="actions">
                          <button
                            className="editBtn"
                            onClick={() => editProduct(product)}
                          >
                            Edit
                          </button>

                          <button
                            className="deleteBtn"
                            onClick={() => deleteProduct(product.id)}
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div className="right">
          <div className="promo">
            <div className="square"></div>

            <h2>Track. Manage. Grow.</h2>

            <p>
              Streamline your inventory with FastAPI & PostgreSQL backend.
            </p>

            <div className="powered">
              POWERED BY <span>FASTAPI</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;