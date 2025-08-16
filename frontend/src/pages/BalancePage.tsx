import React, { useState, useEffect } from 'react';
import { DollarSign, Plus, Minus, RefreshCw, CreditCard } from 'lucide-react';
import { balanceAPI } from '../utils/api';
import { Balance, TransactionHistory } from '../types';
import { STRINGS, COLORS } from '../constants';

const BalancePage: React.FC = () => {
  const [balance, setBalance] = useState<Balance | null>(null);
  const [history, setHistory] = useState<TransactionHistory | null>(null);
  const [loading, setLoading] = useState(false);
  const [topUpAmount, setTopUpAmount] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState<'success' | 'error'>('success');

  const fetchData = async () => {
    try {
      setLoading(true);
      const [balanceResponse, historyResponse] = await Promise.all([
        balanceAPI.getBalance(),
        balanceAPI.getHistory()
      ]);
      setBalance(balanceResponse.data);
      setHistory(historyResponse.data);
    } catch (error: any) {
      showMessage(error.response?.data?.detail || STRINGS.MSG_DATA_LOAD_ERROR, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const showMessage = (text: string, type: 'success' | 'error') => {
    setMessage(text);
    setMessageType(type);
    setTimeout(() => setMessage(''), 5000);
  };

  const handleTopUp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topUpAmount || parseFloat(topUpAmount) <= 0) {
      showMessage(STRINGS.MSG_ENTER_CORRECT_AMOUNT, 'error');
      return;
    }

    try {
      const response = await balanceAPI.topUp({ amount: topUpAmount });
      setBalance(response.data);
      setTopUpAmount('');
      showMessage(STRINGS.MSG_BALANCE_TOPPED_UP, 'success');
      fetchData();
      
      // Notify other components about balance update
      window.dispatchEvent(new Event('balance-updated'));
    } catch (error: any) {
      showMessage(error.response?.data?.detail || STRINGS.MSG_TOP_UP_ERROR, 'error');
    }
  };

  const handleWithdraw = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!withdrawAmount || parseFloat(withdrawAmount) <= 0) {
      showMessage(STRINGS.MSG_ENTER_CORRECT_AMOUNT, 'error');
      return;
    }

    try {
      const response = await balanceAPI.withdraw({ amount: withdrawAmount });
      setBalance(response.data);
      setWithdrawAmount('');
      showMessage(STRINGS.MSG_FUNDS_WITHDRAWN, 'success');
      fetchData();
    } catch (error: any) {
      showMessage(error.response?.data?.detail || STRINGS.MSG_WITHDRAWAL_ERROR, 'error');
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US');
  };

  const formatAmount = (amount: string) => {
    const num = parseFloat(amount);
    return num > 0 ? `+${amount}` : amount;
  };

  if (loading && !balance) {
    return (
      <div className="container">
        <div className="loading">
          <div className="spinner"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <h1 style={{ marginBottom: '32px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <DollarSign size={32} />
        {STRINGS.BALANCE_TITLE}
      </h1>

      {message && (
        <div className={`alert alert-${messageType === 'success' ? 'success' : 'error'}`}>
          {message}
        </div>
      )}

      <div className="grid grid-2">
        <div className="card">
          <h2 style={{ marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <CreditCard size={24} />
            {STRINGS.BALANCE_CURRENT}
          </h2>
          
          <div style={{ 
            textAlign: 'center', 
            padding: '32px',
            background: COLORS.GRADIENT_SUCCESS,
            color: 'white',
            borderRadius: '12px',
            marginBottom: '24px'
          }}>
            <div style={{ fontSize: '48px', fontWeight: 'bold', marginBottom: '8px' }}>
              {balance ? balance.amount : '---'}
            </div>
            <div style={{ fontSize: '18px', opacity: '0.9' }}>
              {STRINGS.BALANCE_CREDITS}
            </div>
          </div>

          <button 
            onClick={fetchData}
            disabled={loading}
            className="btn btn-secondary"
            style={{ width: '100%' }}
          >
            <RefreshCw size={16} className={loading ? 'spin' : ''} />
            {STRINGS.BALANCE_REFRESH}
          </button>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: '20px' }}>{STRINGS.BALANCE_OPERATIONS}</h3>
          
          <form onSubmit={handleTopUp} style={{ marginBottom: '24px' }}>
            <div className="form-group">
              <label className="form-label">{STRINGS.BALANCE_TOP_UP}</label>
              <div style={{ display: 'flex', gap: '8px' }}>
                <input
                  type="number"
                  value={topUpAmount}
                  onChange={(e) => setTopUpAmount(e.target.value)}
                  className="form-control"
                  placeholder={STRINGS.BALANCE_AMOUNT}
                  min="0.01"
                  step="0.01"
                />
                <button type="submit" className="btn btn-primary">
                  <Plus size={16} />
                  {STRINGS.BALANCE_TOP_UP_BUTTON}
                </button>
              </div>
            </div>
          </form>

          <form onSubmit={handleWithdraw}>
            <div className="form-group">
              <label className="form-label">{STRINGS.BALANCE_WITHDRAW}</label>
              <div style={{ display: 'flex', gap: '8px' }}>
                <input
                  type="number"
                  value={withdrawAmount}
                  onChange={(e) => setWithdrawAmount(e.target.value)}
                  className="form-control"
                  placeholder={STRINGS.BALANCE_AMOUNT}
                  min="0.01"
                  step="0.01"
                />
                <button type="submit" className="btn btn-danger">
                  <Minus size={16} />
                  {STRINGS.BALANCE_WITHDRAW_BUTTON}
                </button>
              </div>
            </div>
          </form>
        </div>
      </div>

      {history && (
        <div className="card">
          <h3 style={{ marginBottom: '20px' }}>{STRINGS.BALANCE_HISTORY}</h3>
          
          {history.transactions.length === 0 ? (
            <p style={{ textAlign: 'center', color: COLORS.TEXT_SECONDARY, padding: '40px' }}>
              {STRINGS.BALANCE_NO_TRANSACTIONS}
            </p>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table className="table">
                <thead>
                  <tr>
                    <th>{STRINGS.TABLE_DATE}</th>
                    <th>{STRINGS.TABLE_AMOUNT}</th>
                    <th>{STRINGS.TABLE_TYPE}</th>
                    <th>{STRINGS.TABLE_TASK_ID}</th>
                  </tr>
                </thead>
                <tbody>
                  {history.transactions.map((transaction) => (
                    <tr key={transaction.id}>
                      <td>{formatDate(transaction.timestamp)}</td>
                      <td style={{ 
                        color: parseFloat(transaction.amount) > 0 ? COLORS.SUCCESS : COLORS.ERROR,
                        fontWeight: 'bold'
                      }}>
                        {formatAmount(transaction.amount)} {STRINGS.BALANCE_CREDITS}
                      </td>
                      <td>
                        {parseFloat(transaction.amount) > 0 ? STRINGS.TRANSACTION_TOP_UP : STRINGS.TRANSACTION_WITHDRAWAL}
                      </td>
                      <td>
                        {transaction.task_id || '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default BalancePage;
