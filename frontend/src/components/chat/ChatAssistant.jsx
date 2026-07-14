import {
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
} from "@mui/material";

function ChatAssistant() {
  return (
    <Card
sx={{
borderRadius:3,
boxShadow:3,
height:"100%",
padding:2
}}
>
      <CardContent>

        <Typography variant="h5" gutterBottom>
          AI Assistant
        </Typography>

        <Typography
          variant="body2"
          sx={{
            background: "#f5f5f5",
            padding: 2,
            borderRadius: 2,
            minHeight: 320,
            marginBottom: 2,
          }}
        >
          Hello 👋

          <br />
          <br />

          Tell me about today's doctor interaction.

          <br />
          <br />

          Example:

          <br />

          "I met Dr. Sharma today and discussed our diabetes medicine..."
        </Typography>

        <TextField
          fullWidth
          placeholder="Describe interaction..."
        />

        <Button
          variant="contained"
          fullWidth
          sx={{ marginTop: 2 }}
        >
          Send
        </Button>

      </CardContent>
    </Card>
  );
}

export default ChatAssistant;