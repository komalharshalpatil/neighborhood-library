'use client';

import { useState, useCallback } from 'react';
import { borrowingApi } from '@/lib/api';
import toast from 'react-hot-toast';

interface UseBorrowingReturn {
  showBorrowModal: boolean;
  isBorrowing: boolean;
  returningId: number | null;
  openBorrowModal: () => void;
  closeBorrowModal: () => void;
  handleBorrow: (bookId: number, memberId: number) => Promise<boolean>;
  handleReturn: (bookId: number, memberId: number, borrowingId: number) => Promise<void>;
}

export function useBorrowing(onRefresh: () => void): UseBorrowingReturn {
  const [showBorrowModal, setShowBorrowModal] = useState(false);
  const [isBorrowing, setIsBorrowing] = useState(false);
  const [returningId, setReturningId] = useState<number | null>(null);

  const openBorrowModal = useCallback(() => {
    setShowBorrowModal(true);
  }, []);

  const closeBorrowModal = useCallback(() => {
    setShowBorrowModal(false);
  }, []);

  const handleBorrow = useCallback(async (bookId: number, memberId: number): Promise<boolean> => {
    setIsBorrowing(true);
    try {
      const result = await borrowingApi.borrow({ book_id: bookId, member_id: memberId });
      if (result.success) {
        toast.success('Book borrowed successfully');
        onRefresh();
        return true;
      } else {
        toast.error(result.message || 'Unable to borrow book');
        return false;
      }
    } catch (e: unknown) {
      toast.error(e instanceof Error ? e.message : 'Error borrowing book');
      return false;
    } finally {
      setIsBorrowing(false);
    }
  }, [onRefresh]);

  const handleReturn = useCallback(async (bookId: number, memberId: number, borrowingId: number) => {
    setReturningId(borrowingId);
    try {
      await borrowingApi.return({ book_id: bookId, member_id: memberId });
      toast.success('Book returned successfully');
      onRefresh();
    } catch (e: unknown) {
      toast.error(e instanceof Error ? e.message : 'Error returning book');
    } finally {
      setReturningId(null);
    }
  }, [onRefresh]);

  return {
    showBorrowModal,
    isBorrowing,
    returningId,
    openBorrowModal,
    closeBorrowModal,
    handleBorrow,
    handleReturn,
  };
}
