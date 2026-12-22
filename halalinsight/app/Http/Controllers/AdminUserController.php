<?php

namespace App\Http\Controllers;

use App\Models\Product;
use App\Models\User;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;
use Illuminate\View\View;

class AdminUserController extends Controller
{
    public function edit(Request $request, User $user): View
    {
        abort_unless($request->user()->status === 'admin', 403);
        abort_unless($user->status === 'staff' || $user->status === 'distributor', 404);

        return view('editUser', [
            'user' => $user,
        ]);
    }

    public function update(Request $request, User $user): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);
        abort_unless($user->status === 'staff' || $user->status === 'distributor', 404);

        $validated = $request->validate([
            'first_name' => ['required', 'string', 'max:255'],
            'last_name' => ['required', 'string', 'max:255'],
            'email' => ['required', 'string', 'email', 'max:255', Rule::unique('users')->ignore($user->id)],
            'phone_number' => ['nullable', 'string', 'max:30'],
            'position' => ['nullable', 'string', 'max:255'],
            'company_name' => ['nullable', 'string', 'max:255'],
            'company_address' => ['nullable', 'string', 'max:1000'],
            'business_reg' => ['nullable', 'string', 'max:100'],
        ]);

        $user->fill($validated);
        $user->first_name = trim($validated['first_name']);
        $user->last_name = trim($validated['last_name']);
        $user->save();

        return redirect()
            ->route('admin.database-user')
            ->with('status', 'User account updated successfully.');
    }

    public function destroy(Request $request, User $user): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);
        abort_unless($user->status === 'distributor' || $user->status === 'staff', 404);

        if ($user->products()->exists()) {
            return redirect()
                ->route('admin.database-user.edit', $user)
                ->with('error', 'This  distributor account cannot be deleted because it has submitted a product.');
        }

        if ($user->status === 'staff' && Product::where('reviewer_id', $user->id)
            ->whereIn('status', ['Approved', 'Rejected'])
            ->exists()) {
            return redirect()
                ->route('admin.database-user.edit', $user)
                ->with('error', 'This staff account cannot be deleted because it has reviewed a product.');
        }

        $user->delete();

        return redirect()
            ->route('admin.database-user')
            ->with('status', 'User account deleted successfully.');
    }
}
