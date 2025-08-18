export const COLORS = {
  // Primary colors
  PRIMARY: '#007bff',
  PRIMARY_HOVER: '#0056b3',
  
  // Secondary colors
  SECONDARY: '#6c757d',
  SECONDARY_HOVER: '#545b62',
  
  // Status colors
  SUCCESS: '#28a745',
  SUCCESS_HOVER: '#20c997',
  SUCCESS_LIGHT: '#d4edda',
  SUCCESS_TEXT: '#155724',
  
  ERROR: '#dc3545',
  ERROR_HOVER: '#c82333',
  ERROR_LIGHT: '#f8d7da',
  ERROR_TEXT: '#721c24',
  
  WARNING: '#ffc107',
  
  INFO: '#17a2b8',
  INFO_LIGHT: '#d1ecf1',
  INFO_TEXT: '#0c5460',
  
  // Neutral colors
  WHITE: '#ffffff',
  BLACK: '#000000',
  
  // Gray scale
  GRAY_50: '#f8f9fa',
  GRAY_100: '#f5f5f5',
  GRAY_200: '#e9ecef',
  GRAY_300: '#dee2e6',
  GRAY_400: '#ced4da',
  GRAY_500: '#adb5bd',
  GRAY_600: '#6c757d',
  GRAY_700: '#495057',
  GRAY_800: '#343a40',
  GRAY_900: '#212529',
  
  // Text colors
  TEXT_PRIMARY: '#333',
  TEXT_SECONDARY: '#666',
  TEXT_MUTED: '#999',
  
  // Background colors
  BACKGROUND_LIGHT: '#f5f5f5',
  BACKGROUND_CARD: '#ffffff',
  
  // Border colors
  BORDER_LIGHT: '#ddd',
  BORDER_FOCUS: '#007bff',
  
  // Gradients
  GRADIENT_PRIMARY: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  GRADIENT_SUCCESS: 'linear-gradient(135deg, #28a745 0%, #20c997 100%)',
  
  // Shadow colors
  SHADOW_LIGHT: 'rgba(0, 0, 0, 0.1)',
  SHADOW_MEDIUM: 'rgba(0, 0, 0, 0.2)',
  SHADOW_DARK: 'rgba(0, 0, 0, 0.3)',
  
  // Focus colors
  FOCUS_RING: 'rgba(0, 123, 255, 0.1)',
} as const;

export const SIZES = {
  // Border radius
  BORDER_RADIUS_SM: '4px',
  BORDER_RADIUS: '8px',
  BORDER_RADIUS_LG: '12px',
  BORDER_RADIUS_ROUND: '50%',
  
  // Spacing
  SPACING_XS: '4px',
  SPACING_SM: '8px',
  SPACING: '12px',
  SPACING_MD: '16px',
  SPACING_LG: '20px',
  SPACING_XL: '24px',
  SPACING_XXL: '32px',
  SPACING_XXXL: '40px',
  
  // Font sizes
  FONT_SIZE_XS: '12px',
  FONT_SIZE_SM: '14px',
  FONT_SIZE: '16px',
  FONT_SIZE_LG: '18px',
  FONT_SIZE_XL: '20px',
  FONT_SIZE_XXL: '24px',
  FONT_SIZE_XXXL: '32px',
  FONT_SIZE_JUMBO: '48px',
  
  // Container sizes
  CONTAINER_MAX_WIDTH: '1200px',
  CARD_MAX_WIDTH: '400px',
  
  // Component sizes
  BUTTON_HEIGHT: '40px',
  INPUT_HEIGHT: '44px',
  NAVBAR_HEIGHT: '60px',
  
  // File upload
  FILE_UPLOAD_HEIGHT: '200px',
  
  // Icon sizes
  ICON_SM: '16px',
  ICON: '20px',
  ICON_LG: '24px',
  ICON_XL: '32px',
  ICON_XXL: '48px',
} as const;

export const TRANSITIONS = {
  FAST: '0.1s',
  DEFAULT: '0.2s',
  SLOW: '0.3s',
  
  EASE_IN_OUT: 'ease-in-out',
  EASE_OUT: 'ease-out',
  EASE_IN: 'ease-in',
} as const;

export const Z_INDEX = {
  DROPDOWN: 1000,
  MODAL: 1050,
  TOOLTIP: 1070,
  NAVBAR: 1030,
} as const;
