import { useState } from "react";
import {
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  CircularProgress,
  Box,
} from "@mui/material";

function ChatAssistant() {
  const [inputText, setInputText] = useState("");
  const [chatLog, setChatLog] = useState([
    {
      sender: "ai",
      text: "Hello 👋\n\nTell me about today's doctor interaction.\n\nExample:\n\"I met Dr. Sharma today and discussed our diabetes medicine...\"",
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async () => {
    if (!inputText.trim()) return;

    // 1. Add the user's message to the chat view
    const userMessage = inputText;
    setChatLog((prev) => [...prev, { sender: "user", text: userMessage }]);
    setInputText("");
    setIsLoading(true);

    try {
      // 2. Call your local FastAPI backend server with correct route structure
      const response = await fetch("http://127.0.0.1:8000/interaction/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        // CHANGED: Fixed key name from 'message' to 'text' to resolve the 422 error
        body: JSON.stringify({ text: userMessage }), 
      });

      if (!response.ok) {
        throw new Error(`Server returned status code: ${response.status}`);
      }

      const data = await response.json();

      // 3. Construct a beautiful clear response from the structured AI engine payload
      let aiDisplayResponse = "";
      if (data.extracted_data && data.extracted_data.doctor_name) {
        aiDisplayResponse += `✅ **Extracted Details:**\n• **Doctor:** ${data.extracted_data.doctor_name}\n• **Hospital:** ${data.extracted_data.hospital_name || 'Not provided'}\n• **Type:** ${data.extracted_data.interaction_type || 'Not provided'}\n`;
      }
      
      if (data.missing_fields && data.missing_fields.length > 0) {
        aiDisplayResponse += `\n🔍 **Missing Info Gaps:**\n${data.missing_fields.map(f => `• Missing ${f}`).join("\n")}\n`;
      }
      
      if (data.suggested_follow_up) {
        aiDisplayResponse += `\n💡 **Suggested Next Action:**\n${data.suggested_follow_up}`;
      }

      // Fallback if the payload fields are structurally blank
      if (!aiDisplayResponse) {
        aiDisplayResponse = JSON.stringify(data, null, 2);
      }

      setChatLog((prev) => [
        ...prev,
        { sender: "ai", text: aiDisplayResponse },
      ]);
    } catch (error) {
      console.error("API Error details:", error);
      setChatLog((prev) => [
        ...prev,
        {
          sender: "ai",
          text: `⚠️ Error processing request.\n\nDetails: ${error.message}`,
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card
      sx={{
        borderRadius: 3,
        boxShadow: 3,
        height: "100%",
        padding: 2,
        display: "flex",
        flexDirection: "column",
      }}
    >
      <CardContent sx={{ display: "flex", flexDirection: "column", height: "100%", flexGrow: 1 }}>
        <Typography variant="h5" gutterBottom>
          AI Assistant
        </Typography>

        {/* Chat History Container */}
        <Box
          sx={{
            background: "#f5f5f5",
            padding: 2,
            borderRadius: 2,
            height: 320,
            overflowY: "auto",
            marginBottom: 2,
            display: "flex",
            flexDirection: "column",
            gap: 1.5,
          }}
        >
          {chatLog.map((chat, idx) => (
            <Box
              key={idx}
              sx={{
                alignSelf: chat.sender === "user" ? "flex-end" : "flex-start",
                backgroundColor: chat.sender === "user" ? "#1976d2" : "#e0e0e0",
                color: chat.sender === "user" ? "#ffffff" : "#000000",
                padding: "10px 14px",
                borderRadius: chat.sender === "user" ? "14px 14px 0px 14px" : "14px 14px 14px 0px",
                maxWidth: "85%",
                whiteSpace: "pre-line",
                fontSize: "0.875rem",
              }}
            >
              {chat.text}
            </Box>
          ))}
          {isLoading && (
            <Box sx={{ display: "flex", alignItems: "center", gap: 1, color: "text.secondary" }}>
              <CircularProgress size={16} />
              <Typography variant="caption">AI is thinking...</Typography>
            </Box>
          )}
        </Box>

        {/* Text Field Input */}
        <TextField
          fullWidth
          multiline
          maxRows={3}
          placeholder="Describe interaction..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          disabled={isLoading}
        />

        {/* Send Button */}
        <Button
          variant="contained"
          fullWidth
          sx={{ marginTop: 2 }}
          onClick={handleSend}
          disabled={isLoading || !inputText.trim()}
        >
          {isLoading ? "Processing..." : "Send"}
        </Button>
      </CardContent>
    </Card>
  );
}

export default ChatAssistant;