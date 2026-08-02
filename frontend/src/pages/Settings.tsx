import Sidebar from '@/components/Sidebar';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Moon, Sun, Monitor } from 'lucide-react';
import toast from 'react-hot-toast';

export default function Settings() {
  const handleThemeChange = (theme: 'dark' | 'light' | 'system') => {
    toast.success(`Theme set to ${theme}`);
    // Minimal placeholder for theme changing since it's dark by default
    if (theme === 'light') {
      document.documentElement.classList.remove('dark');
      document.documentElement.classList.add('light');
    } else if (theme === 'dark') {
      document.documentElement.classList.remove('light');
      document.documentElement.classList.add('dark');
    }
  };

  return (
    <div className="flex h-screen bg-[#0f172a] text-slate-100 overflow-hidden">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8">
        <div className="max-w-2xl mx-auto space-y-8">
          <div>
            <h1 className="text-3xl font-bold tracking-tight mb-2">Settings</h1>
            <p className="text-slate-400">Manage your account settings and preferences.</p>
          </div>

          <div className="grid gap-6">
            <Card className="glass-card border-slate-800">
              <CardHeader>
                <CardTitle className="text-white">Appearance</CardTitle>
                <CardDescription className="text-slate-400">
                  Customize how the application looks on your device.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center gap-4">
                  <Button variant="outline" className="bg-slate-900 border-slate-700 hover:bg-slate-800 hover:text-white" onClick={() => handleThemeChange('light')}>
                    <Sun className="w-4 h-4 mr-2" />
                    Light
                  </Button>
                  <Button variant="outline" className="bg-slate-800 border-blue-500 text-white hover:bg-slate-700" onClick={() => handleThemeChange('dark')}>
                    <Moon className="w-4 h-4 mr-2" />
                    Dark
                  </Button>
                  <Button variant="outline" className="bg-slate-900 border-slate-700 hover:bg-slate-800 hover:text-white" onClick={() => handleThemeChange('system')}>
                    <Monitor className="w-4 h-4 mr-2" />
                    System
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card className="glass-card border-slate-800">
              <CardHeader>
                <CardTitle className="text-white">Model Preferences</CardTitle>
                <CardDescription className="text-slate-400">
                  Select the underlying AI model (coming soon).
                </CardDescription>
              </CardHeader>
              <CardContent>
                <select disabled className="w-full h-10 rounded-md border border-slate-700 bg-slate-900 px-3 text-sm text-slate-400 opacity-50 cursor-not-allowed">
                  <option>Lenny Growth Core (Default)</option>
                </select>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  );
}
