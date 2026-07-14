import {
  Box,
  Typography,
  Avatar,
  Chip,
  IconButton,
  Badge,
} from "@mui/material";

import LocalHospitalIcon from "@mui/icons-material/LocalHospital";
import NotificationsNoneRoundedIcon from "@mui/icons-material/NotificationsNoneRounded";
import SmartToyRoundedIcon from "@mui/icons-material/SmartToyRounded";

function Header() {
  return (
    <Box
      sx={{
        width: "100%",
        background: "#fff",
        borderBottom: "1px solid #e5e7eb",
        px: 4,
        py: 2,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        boxShadow: "0 2px 10px rgba(0,0,0,0.05)",
      }}
    >
      <Box display="flex" alignItems="center" gap={2}>
        <Box
          sx={{
            width: 58,
            height: 58,
            borderRadius: 3,
            background:
              "linear-gradient(135deg,#2563eb,#06b6d4)",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <LocalHospitalIcon
            sx={{
              color: "#fff",
              fontSize: 30,
            }}
          />
        </Box>

        <Box>
          <Typography variant="h4" fontWeight={700}>
            AI-First CRM
          </Typography>

          <Typography
            variant="body2"
            color="text.secondary"
          >
            Healthcare Professional Interaction Logger
          </Typography>
        </Box>
      </Box>

      <Box display="flex" alignItems="center" gap={2}>
        <Chip
          icon={<SmartToyRoundedIcon />}
          label="AI Online"
          color="success"
        />

        <IconButton>
          <Badge badgeContent={3} color="error">
            <NotificationsNoneRoundedIcon />
          </Badge>
        </IconButton>

        <Avatar
          sx={{
            bgcolor: "#2563eb",
            width: 46,
            height: 46,
          }}
        >
          Z
        </Avatar>

        <Box>
          <Typography fontWeight={600}>
            Zoya Harmain
          </Typography>

          <Typography
            variant="caption"
            color="text.secondary"
          >
            Medical Representative
          </Typography>
        </Box>
      </Box>
    </Box>
  );
}

export default Header;