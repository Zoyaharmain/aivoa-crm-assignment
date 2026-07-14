import {
  Card,
  CardContent,
  Typography,
  TextField,
  MenuItem,
  Button,
  Grid,
} from "@mui/material";

function InteractionForm() {
  return (
    <Card sx={{ borderRadius: 3, boxShadow: 3, padding: 2 }}>
      <CardContent>
        <Typography
variant="h5"
gutterBottom
sx={{ fontWeight: "bold" }}
>
          Log HCP Interaction
        </Typography>

        <Grid container spacing={2}>

          <Grid item xs={12}>
            <TextField
              label="Doctor Name"
              fullWidth
            />
          </Grid>

          <Grid item xs={6}>
            <TextField
              select
              label="Meeting Type"
              fullWidth
            >
              <MenuItem value="In Person">In Person</MenuItem>
              <MenuItem value="Virtual">Virtual</MenuItem>
              <MenuItem value="Phone Call">Phone Call</MenuItem>
            </TextField>
          </Grid>

          <Grid item xs={6}>
            <TextField
              type="date"
              fullWidth
            />
          </Grid>

          <Grid item xs={12}>
            <TextField
              label="Topics Discussed"
              multiline
              rows={4}
              fullWidth
            />
          </Grid>

          <Grid item xs={12}>
            <TextField
              label="Outcome"
              multiline
              rows={3}
              fullWidth
            />
          </Grid>

          <Grid item xs={12}>
            <TextField
              label="Follow-up Actions"
              multiline
              rows={3}
              fullWidth
            />
          </Grid>

          <Grid item xs={12}>
            <Button
              variant="contained"
              fullWidth
              size="large"
            >
              Save Interaction
            </Button>
          </Grid>

        </Grid>

      </CardContent>
    </Card>
  );
}

export default InteractionForm;