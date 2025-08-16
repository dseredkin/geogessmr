import React, { useState, useEffect } from 'react';
import { DollarSign, RefreshCw } from 'lucide-react';
import { balanceAPI } from '../utils/api';
import { Balance } from '../types';
import { STRINGS } from '../constants';

const BalanceDisplay: React.FC = () => {
  const [balance, setBalance] = useState<Balance | null>(null);
  const [loading, setLoading] = useState(false);

  const fetchBalance = async () => {
    try {
      setLoading(true);
      const response = await balanceAPI.getBalance();
      setBalance(response.data);
    } catch (error) {
      console.error('Failed to fetch balance:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBalance();
    
    // Listen for balance updates from other components
    const handleBalanceUpdate = () => {
      fetchBalance();
    };
    
    window.addEventListener('balance-updated', handleBalanceUpdate);
    
    return () => {
      window.removeEventListener('balance-updated', handleBalanceUpdate);
    };
  }, []);

  return (
    <div className="balance-display">
      <DollarSign size={18} />
      <span>{balance ? `${balance.amount} ${STRINGS.BALANCE_CREDITS}` : '---'}</span>
      <button
        onClick={fetchBalance}
        disabled={loading}
        style={{
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          color: 'inherit',
          padding: '2px',
        }}
      >
        <RefreshCw size={14} className={loading ? 'spin' : ''} />
      </button>
    </div>
  );
};

export default BalanceDisplay;
