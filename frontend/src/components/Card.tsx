import React from 'react';

export const Card: React.FC<React.HTMLAttributes<HTMLDivElement>> = ({ children, style, className = '', ...props }) => {
  return (
    <div 
      className={`brutal-border brutal-shadow ${className}`}
      style={{
        padding: '2rem',
        backgroundColor: 'white',
        ...style
      }}
      {...props}
    >
      {children}
    </div>
  );
};
