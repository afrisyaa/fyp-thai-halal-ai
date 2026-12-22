<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Validation\ValidationException;

class LoginController extends Controller
{
    public function destroy(Request $request): RedirectResponse
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('login');
    }

    public function store(Request $request): RedirectResponse
    {
        $credentials = $request->validate([
            'email' => ['required', 'email'],
            'password' => ['required', 'string'],
        ]);

        if (! Auth::attempt($credentials)) {
            throw ValidationException::withMessages([
                'email' => 'Email and password do not match.',
            ]);
        }

        $status = Auth::user()->status;

        if (! in_array($status, ['staff', 'distributor', 'admin'], true)) {
            Auth::logout();
            $request->session()->invalidate();
            $request->session()->regenerateToken();

            throw ValidationException::withMessages([
                'email' => 'This email address is not registered.',
            ]);
        }

        $request->session()->regenerate();

        if ($status === 'staff') {
            return redirect()->route('staff.dashboard');
        }
        else if ($status === 'admin'){
            return redirect()->route('admin.dashboard');
        }

        return redirect()->intended(route('distributor.dashboard'));
    }
}