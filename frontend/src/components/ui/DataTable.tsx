'use client';

import { ReactNode, useState, useMemo } from 'react';
import { LoadingSpinner } from './LoadingSpinner';
import { EmptyState } from './EmptyState';
import styles from './DataTable.module.css';
import { PAGINATION } from '@/lib/constants';
import { PaginationInfo } from '@/lib/api';

export interface Column<T> {
  key: string;
  header: string;
  render?: (item: T) => ReactNode;
  sortable?: boolean;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  keyExtractor: (item: T) => string | number;
  isLoading?: boolean;
  emptyState?: {
    icon?: string;
    title: string;
    description?: string;
    action?: { label: string; onClick: () => void };
  };
  searchPlaceholder?: string;
  searchValue?: string;
  onSearchChange?: (value: string) => void;
  actions?: ReactNode;
  // Server-side pagination props
  pagination?: PaginationInfo;
  onPageChange?: (offset: number) => void;
  pageSize?: number;
}

export function DataTable<T extends object>({
  columns,
  data,
  keyExtractor,
  isLoading = false,
  emptyState,
  searchPlaceholder,
  searchValue,
  onSearchChange,
  actions,
  pagination,
  onPageChange,
  pageSize = PAGINATION.DEFAULT_PAGE_SIZE,
}: DataTableProps<T>) {
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('asc');

  // Client-side sorting only (pagination is server-side)
  const sortedData = useMemo(() => {
    if (!sortKey) return data;
    return [...data].sort((a, b) => {
      const aVal = (a as Record<string, unknown>)[sortKey];
      const bVal = (b as Record<string, unknown>)[sortKey];
      if (aVal === bVal) return 0;
      if (aVal === null || aVal === undefined) return 1;
      if (bVal === null || bVal === undefined) return -1;
      const comparison = aVal < bVal ? -1 : 1;
      return sortDirection === 'asc' ? comparison : -comparison;
    });
  }, [data, sortKey, sortDirection]);

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDirection(prev => (prev === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortKey(key);
      setSortDirection('asc');
    }
  };

  // Calculate pagination values
  const currentPage = pagination ? Math.floor(pagination.offset / pageSize) + 1 : 1;
  const totalPages = pagination ? Math.ceil(pagination.total / pageSize) : 1;
  const showPagination = pagination && pagination.total > pageSize;

  const goToPage = (page: number) => {
    if (onPageChange) {
      onPageChange((page - 1) * pageSize);
    }
  };

  return (
    <div className={styles.container}>
      {(searchPlaceholder || actions) && (
        <div className={styles.toolbar}>
          {searchPlaceholder && onSearchChange && (
            <input
              type="text"
              className={styles.searchInput}
              placeholder={searchPlaceholder}
              value={searchValue || ''}
              onChange={e => onSearchChange(e.target.value)}
            />
          )}
          {actions && <div className={styles.actions}>{actions}</div>}
        </div>
      )}

      {isLoading ? (
        <div className={styles.loadingContainer}>
          <LoadingSpinner text="Loading data..." />
        </div>
      ) : data.length === 0 && emptyState ? (
        <EmptyState {...emptyState} />
      ) : (
        <>
          <div className={styles.tableWrapper}>
            <table className={styles.table}>
              <thead>
                <tr>
                  {columns.map(col => (
                    <th
                      key={col.key}
                      className={col.sortable ? styles.sortable : ''}
                      onClick={() => col.sortable && handleSort(col.key)}
                    >
                      {col.header}
                      {col.sortable && sortKey === col.key && (
                        <span className={styles.sortIndicator}>
                          {sortDirection === 'asc' ? ' ↑' : ' ↓'}
                        </span>
                      )}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sortedData.map(item => (
                  <tr key={keyExtractor(item)}>
                    {columns.map(col => (
                      <td key={col.key}>
                        {col.render ? col.render(item) : String((item as Record<string, unknown>)[col.key] ?? '-')}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {showPagination && (
            <div className={styles.pagination}>
              <span className={styles.pageInfo}>
                Showing {pagination.offset + 1} to{' '}
                {Math.min(pagination.offset + data.length, pagination.total)} of {pagination.total}
              </span>
              <div className={styles.pageButtons}>
                <button
                  className={styles.pageButton}
                  onClick={() => goToPage(1)}
                  disabled={currentPage === 1}
                >
                  «
                </button>
                <button
                  className={styles.pageButton}
                  onClick={() => goToPage(currentPage - 1)}
                  disabled={currentPage === 1}
                >
                  ‹
                </button>
                <span className={styles.currentPage}>
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className={styles.pageButton}
                  onClick={() => goToPage(currentPage + 1)}
                  disabled={currentPage === totalPages}
                >
                  ›
                </button>
                <button
                  className={styles.pageButton}
                  onClick={() => goToPage(totalPages)}
                  disabled={currentPage === totalPages}
                >
                  »
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
