import Webcam from "react-webcam";
import { useRef, useState } from "react";
import axios from "axios";

function App() {
	const webcamRef = useRef(null);

	const [name, setName] = useState("");

	const [result, setResult] = useState("");

	const capture = async (type) => {
		const imageSrc = webcamRef.current.getScreenshot();

		const base64 = imageSrc.split(",")[1];

		if (type === "register") {
			await axios.post("http://127.0.0.1:8000/register", {
				name,
				image: base64,
			});

			alert("Registered!");
		} else {
			const res = await axios.post("http://127.0.0.1:8000/recognize", {
				image: base64,
			});

			setResult(JSON.stringify(res.data));
		}
	};

	return (
		<div
			style={{
				display: "flex",
				flexDirection: "column",
				alignItems: "center",
				gap: "20px",
				marginTop: "20px",
			}}
		>
			<h1>Smart Face Lock</h1>

			<Webcam ref={webcamRef} screenshotFormat="image/jpeg" />

			<input placeholder="Enter name" value={name} onChange={(e) => setName(e.target.value)} />

			<div
				style={{
					display: "flex",
					gap: "10px",
				}}
			>
				<button onClick={() => capture("register")}>Register Face</button>

				<button onClick={() => capture("recognize")}>Recognize</button>
			</div>

			<h2>{result}</h2>
		</div>
	);
}

export default App;
