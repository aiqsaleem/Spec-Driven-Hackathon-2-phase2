'use client';

import { useAuth } from '@/lib/auth/useAuth';
import { Button } from '@/components/ui/Button';

export const SignOutButton: React.FC = () => {
  const { user, signOut } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="flex items-center gap-4">
      <span className="text-sm text-gray-700">{user.email}</span>
      <Button variant="secondary" onClick={signOut}>
        Sign Out
      </Button>
    </div>
  );
};
