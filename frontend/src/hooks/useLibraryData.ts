'use client';

import { useState, useEffect, useCallback } from 'react';
import { borrowingApi, configApi, Borrowing, AppConfig, PaginationInfo } from '@/lib/api';
import { PAGINATION } from '@/lib/constants';

interface UseLibraryDataReturn {
  // Borrowed data with pagination
  borrowed: Borrowing[];
  borrowedPagination: PaginationInfo | null;
  borrowedOffset: number;
  setBorrowedOffset: (offset: number) => void;
  
  // Overdue data with pagination
  overdue: Borrowing[];
  overduePagination: PaginationInfo | null;
  overdueOffset: number;
  setOverdueOffset: (offset: number) => void;
  
  // Config
  appConfig: AppConfig | null;
  
  // State
  isLoading: boolean;
  error: string | null;
  setError: (error: string | null) => void;
  
  // Actions
  refetchBorrowed: () => Promise<void>;
  refetchOverdue: () => Promise<void>;
  refetchBorrowingData: () => Promise<void>;
  refetchConfig: () => Promise<void>;
}

export function useLibraryData(): UseLibraryDataReturn {
  const [borrowed, setBorrowed] = useState<Borrowing[]>([]);
  const [borrowedPagination, setBorrowedPagination] = useState<PaginationInfo | null>(null);
  const [borrowedOffset, setBorrowedOffset] = useState(0);
  
  const [overdue, setOverdue] = useState<Borrowing[]>([]);
  const [overduePagination, setOverduePagination] = useState<PaginationInfo | null>(null);
  const [overdueOffset, setOverdueOffset] = useState(0);
  
  const [appConfig, setAppConfig] = useState<AppConfig | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetchBorrowed = useCallback(async () => {
    try {
      const response = await borrowingApi.getBorrowed({
        limit: PAGINATION.DEFAULT_PAGE_SIZE,
        offset: borrowedOffset,
      });
      setBorrowed(response.data);
      setBorrowedPagination(response.pagination);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load borrowed books');
    }
  }, [borrowedOffset]);

  const refetchOverdue = useCallback(async () => {
    try {
      const response = await borrowingApi.getOverdue({
        limit: PAGINATION.DEFAULT_PAGE_SIZE,
        offset: overdueOffset,
      });
      setOverdue(response.data);
      setOverduePagination(response.pagination);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load overdue books');
    }
  }, [overdueOffset]);

  const refetchConfig = useCallback(async () => {
    try {
      const config = await configApi.get();
      setAppConfig(config);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load config');
    }
  }, []);

  const fetchInitialData = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      await Promise.all([refetchBorrowed(), refetchOverdue(), refetchConfig()]);
    } finally {
      setIsLoading(false);
    }
  }, [refetchBorrowed, refetchOverdue, refetchConfig]);

  useEffect(() => {
    fetchInitialData();
  }, [fetchInitialData]);

  // Combined refresh for both borrowed and overdue (used after return/borrow actions)
  const refetchBorrowingData = useCallback(async () => {
    await Promise.all([refetchBorrowed(), refetchOverdue()]);
  }, [refetchBorrowed, refetchOverdue]);

  return {
    borrowed,
    borrowedPagination,
    borrowedOffset,
    setBorrowedOffset,
    overdue,
    overduePagination,
    overdueOffset,
    setOverdueOffset,
    appConfig,
    isLoading,
    error,
    setError,
    refetchBorrowed,
    refetchOverdue,
    refetchBorrowingData,
    refetchConfig,
  };
}
