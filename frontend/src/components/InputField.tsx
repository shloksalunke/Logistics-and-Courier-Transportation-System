import React from 'react';

interface InputFieldProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
}

export const InputField: React.FC<InputFieldProps> = ({ label, style, ...props }) => {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', marginBottom: '1rem', ...style }}>
      <label style={{ marginBottom: '0.5rem', fontWeight: 'bold', textTransform: 'uppercase', fontSize: '0.875rem' }}>
        {label}
      </label>
      <input 
        className="brutal-border"
        style={{ 
          padding: '0.75rem', 
          outline: 'none', 
          backgroundColor: 'white', 
          fontFamily: 'inherit',
          fontWeight: 600,
          fontSize: '1rem' 
        }}
        onFocus={(e) => e.target.classList.add('brutal-shadow')}
        onBlur={(e) => e.target.classList.remove('brutal-shadow')}
        {...props}
      />
    </div>
  );
};

interface SelectFieldProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  options: { label: string; value: string }[];
}

export const SelectField: React.FC<SelectFieldProps> = ({ label, options, style, ...props }) => {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', marginBottom: '1rem', ...style }}>
      <label style={{ marginBottom: '0.5rem', fontWeight: 'bold', textTransform: 'uppercase', fontSize: '0.875rem' }}>
        {label}
      </label>
      <select 
        className="brutal-border"
        style={{ 
          padding: '0.75rem', 
          outline: 'none', 
          backgroundColor: 'white', 
          fontFamily: 'inherit',
          fontWeight: 600,
          cursor: 'pointer',
          fontSize: '1rem' 
        }}
        onFocus={(e) => e.target.classList.add('brutal-shadow')}
        onBlur={(e) => e.target.classList.remove('brutal-shadow')}
        {...props}
      >
        <option value="" disabled>Select an option</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>{opt.label}</option>
        ))}
      </select>
    </div>
  );
};
