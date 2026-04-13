import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'accent' | 'danger';
  size?: 'sm' | 'md' | 'lg';
}

export const Button: React.FC<ButtonProps> = ({ 
  children, 
  variant = 'primary', 
  size = 'md', 
  style,
  ...props 
}) => {
  
  const getPadding = () => {
    if (size === 'sm') return '0.5rem 1rem';
    if (size === 'lg') return '1rem 2rem';
    return '0.75rem 1.5rem';
  };

  const getFontSize = () => {
    if (size === 'sm') return '0.875rem';
    if (size === 'lg') return '1.125rem';
    return '1rem';
  };

  const getVariantStyles = () => {
    switch (variant) {
      case 'primary':
        return { backgroundColor: 'var(--primary-color)', color: 'white' };
      case 'secondary':
        return { backgroundColor: 'var(--secondary-color)', color: 'white' };
      case 'accent':
        return { backgroundColor: 'var(--accent-color)', color: 'black' };
      case 'danger':
        return { backgroundColor: 'var(--danger-color)', color: 'white' };
      default:
        return {};
    }
  };

  return (
    <button 
      className="brutal-border brutal-shadow brutal-shadow-interactive"
      style={{
        padding: getPadding(),
        fontSize: getFontSize(),
        fontWeight: 'bold',
        textTransform: 'uppercase',
        transition: 'background-color 0.2s',
        ...getVariantStyles(),
        ...style
      }}
      {...props}
    >
      {children}
    </button>
  );
};
