'use client';

import { useState, useEffect } from 'react';
import { ErrorBoundary } from '@/components/ErrorBoundary';
import { ToastProvider } from '@/components/ui';
import { Dashboard } from '@/components/dashboard';
import { BooksTab } from '@/components/books';
import { MembersTab } from '@/components/members';
import { BorrowingTab } from '@/components/borrowing';
import { useLibraryData } from '@/hooks';
import styles from './page.module.css';

type Tab = 'dashboard' | 'books' | 'members' | 'borrowing';

export default function Home() {
  const [tab, setTab] = useState<Tab>('dashboard');
  const { 
    borrowed, 
    borrowedPagination,
    borrowedOffset,
    setBorrowedOffset,
    overdue, 
    appConfig, 
    isLoading, 
    error,
    refetchBorrowed,
    refetchBorrowingData,
  } = useLibraryData();

  // Refetch borrowed when offset changes
  useEffect(() => {
    refetchBorrowed();
  }, [borrowedOffset, refetchBorrowed]);

  return (
    <ErrorBoundary>
      <ToastProvider />
      <header className={styles.header}>
        <div className={styles.container}>
          <h1 className={styles.title}>📚 Neighborhood Library</h1>
          <nav className={styles.nav}>
            {(['dashboard', 'books', 'members', 'borrowing'] as Tab[]).map(t => (
              <a
                key={t}
                href="#"
                className={`${styles.navLink} ${tab === t ? styles.navLinkActive : ''}`}
                onClick={e => { e.preventDefault(); setTab(t); }}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </a>
            ))}
          </nav>
        </div>
      </header>

      <main className={styles.main}>
        {error && <div className={styles.error}>{error}</div>}

        {tab === 'dashboard' && (
          <Dashboard
            borrowed={borrowed}
            overdue={overdue}
            isLoading={isLoading}
          />
        )}

        {tab === 'books' && (
          <BooksTab appConfig={appConfig} />
        )}

        {tab === 'members' && (
          <MembersTab />
        )}

        {tab === 'borrowing' && (
          <BorrowingTab
            borrowed={borrowed}
            pagination={borrowedPagination}
            offset={borrowedOffset}
            setOffset={setBorrowedOffset}
            isLoading={isLoading}
            onRefresh={refetchBorrowingData}
          />
        )}
      </main>
    </ErrorBoundary>
  );
}
