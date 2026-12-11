
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Cyberbullying Detection</title>
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0; min-height: 100vh; padding: 20px;
            display: flex; justify-content: center; align-items: center;
            font-family: Arial, sans-serif; color: white;
            background: linear-gradient(135deg, #0f172a, #164e63);
        }
        .card {
            width: 100%; max-width: 600px; padding: 30px;
            background: #1e293b; border-radius: 18px;
            box-shadow: 0 10px 35px #0005;
        }
        h1 { color: #38bdf8; text-align: center; }
        p { color: #cbd5e1; }
        textarea {
            width: 100%; height: 130px; padding: 12px;
            border-radius: 8px; font-size: 16px; margin-top: 12px;
        }
        button {
            width: 100%; padding: 14px; margin-top: 15px;
            background: #0284c7; color: white; border: none;
            border-radius: 8px; font-size: 16px; cursor: pointer;
        }
        .result {
            margin-top: 20px; padding: 15px;
            background: #0f172a; border-radius: 8px;
            text-align: center;
        }
        .subtitle { text-align: center; }
    </style>
</head>
<body>
    <main class="card">
        <h1>🛡️ AI Cyberbullying Detection</h1>
        <p class="subtitle">Online Comment Safety Analyzer</p>

        <form method="POST">
            <label for="message">Enter your comment:</label>
            <textarea id="message" name="message"
                placeholder="Type a message to analyze..."
                required>{{ message }}</textarea>
            <button type="submit">Analyze Comment</button>
        </form>

        {% if result %}
        <div class="result" role="status">{{ result }}</div>
        {% endif %}

        <p class="subtitle">Educational prototype — keyword-based detection.</p>
    </main>
</body>
</html>
