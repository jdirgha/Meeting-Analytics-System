import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Box,
  Typography,
  Divider,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  Mic as MicIcon,
  Assessment as AssessmentIcon,
  RadioButtonChecked as LiveIcon,
  ListAlt as ListAltIcon,
} from '@mui/icons-material';

const drawerWidth = 240;

const menuItems = [
  { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard' },
  { text: 'Live Meeting', icon: <LiveIcon />, path: '/live' },
  { text: 'Meetings', icon: <ListAltIcon />, path: '/meetings' },
];

function Sidebar({ mobileOpen, onDrawerToggle }) {
  const navigate = useNavigate();
  const location = useLocation();

  const drawer = (
    <Box sx={{ 
      background: 'linear-gradient(180deg, #FFFFFF 0%, #F8FAFF 100%)',
      height: '100%',
    }}>
      <Toolbar sx={{ 
        py: 2.5,
        background: 'linear-gradient(135deg, #6B8DD6 0%, #9BB4E8 100%)',
      }}>
        <AssessmentIcon sx={{ mr: 1.5, color: 'white', fontSize: 32 }} />
        <Typography variant="h6" noWrap component="div" sx={{ 
          color: 'white',
          fontWeight: 700,
          letterSpacing: '-0.5px',
        }}>
          Meeting Analytics
        </Typography>
      </Toolbar>
      <Divider sx={{ borderColor: 'rgba(107, 141, 214, 0.1)' }} />
      <List sx={{ px: 2, pt: 2 }}>
        {menuItems.map((item) => (
          <ListItem key={item.text} disablePadding sx={{ mb: 1 }}>
            <ListItemButton
              selected={location.pathname === item.path}
              onClick={() => {
                navigate(item.path);
                if (mobileOpen) {
                  onDrawerToggle();
                }
              }}
              sx={{
                borderRadius: 3,
                py: 1.5,
                '&.Mui-selected': {
                  background: 'linear-gradient(135deg, #6B8DD6 0%, #9BB4E8 100%)',
                  color: 'white',
                  boxShadow: '0 4px 12px rgba(107, 141, 214, 0.3)',
                  '&:hover': {
                    background: 'linear-gradient(135deg, #4A6FB5 0%, #6B8DD6 100%)',
                  },
                },
                '&:hover': {
                  backgroundColor: 'rgba(107, 141, 214, 0.08)',
                },
              }}
            >
              <ListItemIcon sx={{ 
                color: location.pathname === item.path ? 'white' : 'primary.main',
                minWidth: 40,
              }}>
                {item.icon}
              </ListItemIcon>
              <ListItemText 
                primary={item.text}
                primaryTypographyProps={{
                  fontWeight: location.pathname === item.path ? 600 : 500,
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  );

  return (
    <Box
      component="nav"
      sx={{ width: { sm: drawerWidth }, flexShrink: { sm: 0 } }}
    >
      {/* Mobile drawer */}
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={onDrawerToggle}
        ModalProps={{
          keepMounted: true, // Better open performance on mobile
        }}
        sx={{
          display: { xs: 'block', sm: 'none' },
          '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
        }}
      >
        {drawer}
      </Drawer>
      {/* Desktop drawer */}
      <Drawer
        variant="permanent"
        sx={{
          display: { xs: 'none', sm: 'block' },
          '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
        }}
        open
      >
        {drawer}
      </Drawer>
    </Box>
  );
}

export default Sidebar;

