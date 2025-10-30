import React from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Box,
} from '@mui/material';
import {
  Menu as MenuIcon,
  CloudUpload as UploadIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

const drawerWidth = 240;

function Topbar({ onMenuClick }) {
  const navigate = useNavigate();

  return (
    <AppBar
      position="fixed"
      elevation={0}
      sx={{
        width: { sm: `calc(100% - ${drawerWidth}px)` },
        ml: { sm: `${drawerWidth}px` },
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(10px)',
        borderBottom: '1px solid rgba(107, 141, 214, 0.1)',
        boxShadow: '0 4px 20px rgba(107, 141, 214, 0.05)',
      }}
    >
      <Toolbar sx={{ py: 1 }}>
        <IconButton
          edge="start"
          onClick={onMenuClick}
          sx={{ 
            mr: 2, 
            display: { sm: 'none' },
            color: 'primary.main',
          }}
        >
          <MenuIcon />
        </IconButton>
        <Typography 
          variant="h6" 
          noWrap 
          component="div" 
          sx={{ 
            flexGrow: 1,
            background: 'linear-gradient(135deg, #6B8DD6 0%, #F78CA2 100%)',
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            fontWeight: 700,
            letterSpacing: '-0.5px',
          }}
        >
          Meeting Analytics Dashboard
        </Typography>
        <Box>
          <IconButton
            onClick={() => navigate('/meetings')}
            title="Upload Meeting"
            sx={{
              background: 'linear-gradient(135deg, #6B8DD6 0%, #9BB4E8 100%)',
              color: 'white',
              '&:hover': {
                background: 'linear-gradient(135deg, #4A6FB5 0%, #6B8DD6 100%)',
                boxShadow: '0 4px 12px rgba(107, 141, 214, 0.3)',
              },
            }}
          >
            <UploadIcon />
          </IconButton>
        </Box>
      </Toolbar>
    </AppBar>
  );
}

export default Topbar;

