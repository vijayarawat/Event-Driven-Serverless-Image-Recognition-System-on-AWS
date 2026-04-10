  import React, { useState } from "react";

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [imageId, setImageId] = useState("");
  const [labels, setLabels] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    setImage(file);
    setPreview(URL.createObjectURL(file));
  };

  const uploadImage = async () => {
    if (!image) return alert("Select image first");

    const formData = new FormData();
    formData.append("image", image);

    setLoading(true);

    const res = await fetch("http://127.0.0.1:5000/upload", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    setImageId(data.image_id);

    // Poll for result (Lambda async)
    fetchResult(data.image_id);
  };

  const fetchResult = async (id) => {
    let attempts = 0;

    const interval = setInterval(async () => {
      attempts++;

      const res = await fetch(`http://127.0.0.1:5000/result/${id}`);
      if(!res.ok)  return 
      const data =
       await res.json();

      if (data.labels) {
        setLabels(data.labels);
        setLoading(false);
        clearInterval(interval);
      }

      if (attempts > 10) {
        setLoading(false);
        clearInterval(interval);
        alert("Processing taking too long");
      }
    }, 2000);
  };

  return (
    <div style={{ padding: 40 }}>
      <h1>🧠 Image Analyzer</h1>

      <input type="file" onChange={handleFileChange} />

      {preview && (
        <div>
          <h3>Preview:</h3>
          <img src={preview} alt="preview" width="300" />
        </div>
      )}

      <br />

      <button onClick={uploadImage}>Upload & Analyze</button>

      {loading && <p>⏳ Processing image...</p>}

      {labels.length > 0 && (
        <div>
          <h3>Detected Labels:</h3>
          <ul>
            {labels.map((label, index) => (
              <li key={index}>
                {label.name} - {label.confidence.toFixed(2)}%
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default App;