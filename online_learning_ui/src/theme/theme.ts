import { createTheme } from "@mui/material/styles";

const theme = createTheme({
  palette: {
    mode: "dark",
    primary: {
      main: "#0C1B2A", 
    },
    secondary: {
      main: "#FF4D00", 
    },
    background: {
      default: "#102538", 
      paper: "#1B2A3C",   
    },
    text: {
      primary: "#ffffff",
      secondary: "#A0AEC0",
    },
  },
  typography: {
    fontFamily: "Roboto, sans-serif",
    h6: {
      fontWeight: 700,
      letterSpacing: "0.5px",
    },
    button: {
      textTransform: "uppercase",
      fontWeight: 600,
    },
  },
});

export default theme;
