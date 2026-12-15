<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;

class DistributorProfileController extends Controller
{
    public function update(Request $request): RedirectResponse
    {
        $user = $request->user();
        abort_unless($user->status === 'distributor', 403);

        $section = $request->input('section');

        if ($section === 'company') {
            $validated = $request->validate([
                'company_name' => ['required', 'string', 'max:255'],
                'company_address' => ['required', 'string', 'max:1000'],
                'business_reg' => ['required', 'string', 'max:100'],
            ]);

            $user->company_name = trim($validated['company_name']);
            $user->company_address = trim($validated['company_address']);
            $user->business_reg = trim($validated['business_reg']);
            $user->save();

            return redirect()
                ->route('distributor.profile')
                ->with('status', 'Company information updated successfully.');
        }

        if ($section === 'personal') {
            $validated = $request->validate([
                'first_name' => ['required', 'string', 'max:255'],
                'last_name' => ['required', 'string', 'max:255'],
                'phone_number' => ['nullable', 'string', 'max:30'],
                'email' => ['required', 'string', 'email', 'max:255', Rule::unique('users')->ignore($user->id)],
                'position' => ['nullable', 'string', 'max:255'],
            ]);

            $user->fill($validated);
            $user->first_name = trim($validated['first_name']);
            $user->last_name = trim($validated['last_name']);
            $user->save();

            return redirect()
                ->route('distributor.profile')
                ->with('status', 'Personal information updated successfully.');
        }

        abort(422);
    }
}
