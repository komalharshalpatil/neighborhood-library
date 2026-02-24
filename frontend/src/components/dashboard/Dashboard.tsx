'use client';

import { useEffect } from 'react';
import { Borrowing } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { SkeletonDashboard } from '@/components/ui';
import { useBooks, useMembers } from '@/hooks';
import styles from './Dashboard.module.css';

interface DashboardProps {
  borrowed: Borrowing[];
  overdue: Borrowing[];
  isLoading: boolean;
}

export function Dashboard({ borrowed, overdue, isLoading }: DashboardProps) {
  const { books, fetchBooks, pagination: booksPagination } = useBooks();
  const { members, fetchMembers, pagination: membersPagination } = useMembers();

  useEffect(() => {
    fetchBooks();
    fetchMembers();
  }, [fetchBooks, fetchMembers]);

  if (isLoading) {
    return <SkeletonDashboard />;
  }

  const totalBooks = books.reduce((sum, b) => sum + b.total_copies, 0);
  const availableBooks = books.reduce((sum, b) => sum + b.available_copies, 0);

  return (
    <>
      <div className={styles.stats}>
        <div className={styles.statCard}>
          <h3 className={styles.statValue}>{booksPagination?.total || books.length}</h3>
          <p className={styles.statLabel}>Book Titles</p>
        </div>
        <div className={styles.statCard}>
          <h3 className={styles.statValue}>{totalBooks}</h3>
          <p className={styles.statLabel}>Total Copies</p>
        </div>
        <div className={styles.statCard}>
          <h3 className={styles.statValue}>{availableBooks}</h3>
          <p className={styles.statLabel}>Available</p>
        </div>
        <div className={styles.statCard}>
          <h3 className={styles.statValue}>{membersPagination?.total || members.length}</h3>
          <p className={styles.statLabel}>Members</p>
        </div>
        <div className={styles.statCard}>
          <h3 className={styles.statValue}>{borrowed.length}</h3>
          <p className={styles.statLabel}>Currently Borrowed</p>
        </div>
        <div className={`${styles.statCard} ${overdue.length > 0 ? styles.statCardDanger : ''}`}>
          <h3 className={styles.statValue}>{overdue.length}</h3>
          <p className={styles.statLabel}>Overdue</p>
        </div>
      </div>

      {overdue.length > 0 && (
        <div className={styles.card}>
          <h2 className={styles.cardTitle}>⚠️ Overdue Books</h2>
          <div className={styles.tableWrapper}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th>Book</th>
                  <th>Member</th>
                  <th>Due Date</th>
                  <th>Days Overdue</th>
                  <th>Fine</th>
                </tr>
              </thead>
              <tbody>
                {overdue.map(b => (
                  <tr key={b.id}>
                    <td>{b.title}</td>
                    <td>{b.member_name}</td>
                    <td>{formatDate(b.due_date)}</td>
                    <td>
                      <span className={styles.badgeDanger}>{b.days_overdue} days</span>
                    </td>
                    <td>
                      <span className={styles.badgeDanger}>
                        ${Number(b.calculated_fine || 0).toFixed(2)}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
