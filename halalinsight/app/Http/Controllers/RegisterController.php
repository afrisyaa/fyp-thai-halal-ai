<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Validation\Rules\Password;

class RegisterController extends Controller
{
    public function store(Request $request): RedirectResponse
    {
        $validated = $request->validate([
            'first_name' => ['required', 'string', 'max:255'],
            'last_name' => ['required', 'string', 'max:255'],
            'email' => ['required', 'string', 'email', 'max:255', 'unique:users,email'],
            'phone_number' => ['required', 'string', 'max:30'],
            'position' => ['required', 'string', 'max:255'],
            'password' => ['required', 'confirmed', Password::min(8)],
            'company_name' => ['required', 'string', 'max:255'],
            'company_address' => ['required', 'string', 'max:1000'],
            'business_reg' => ['required', 'string', 'max:100'],
            'status' => ['required', 'string', 'in:distributor,staff'],
        ]);

        $user = new User($validated);
        $user->first_name = $validated['first_name'];
        $user->last_name = $validated['last_name'];
        $user->status = $validated['status'];
        $user->save();

        return redirect()->route('login')->with('status', 'Your account has been created. You can now sign in.');
    }
}