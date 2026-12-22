<?php

namespace App\Http\Controllers;

use App\Jobs\AnalyzeProductWithAi;
use App\Models\Product;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;
use Throwable;

class ProductController extends Controller
{
    public function store(Request $request): RedirectResponse
    {
        $user = $request->user();
        abort_unless($user && $user->status === 'distributor', 403);

        $validated = $request->validate([
            'product_name' => ['required', 'string', 'max:255'],
            'ingredient_image' => ['required', 'image', 'max:5120'],
        ]);

        $imagePath = $request->file('ingredient_image')->store('ingredient-images', 'public');

        if ($imagePath === false) {
            abort(500, 'The ingredient image could not be saved.');
        }

        try {
            $product = $user->products()->create([
                'product_name' => $validated['product_name'],
                'ingredient_image' => $imagePath,
                'workflow_status' => 'Submitted',
            ]);
        } catch (Throwable $exception) {
            Storage::disk('public')->delete($imagePath);

            throw $exception;
        }

        if (! app()->runningUnitTests()) {
            AnalyzeProductWithAi::dispatch($product);
        }

        return redirect()
            ->route('distributor.upload-product')
            ->with('status', 'Product uploaded successfully.');
    }

    public function updateVerificationDecision(Request $request, Product $product): RedirectResponse
    {
        abort_unless($request->user()->status === 'staff', 403);
        abort_unless(in_array($product->status, ['Doubtful', 'Verifying'], true), 403);

        $validated = $request->validate([
            'status' => ['required', 'in:Approved,Rejected'],
            'comment' => ['nullable', 'string', 'max:255'],
        ]);

        $reviewer = $request->user();

        DB::transaction(function () use ($product, $validated, $reviewer): void {
            $product->update([
                'status' => $validated['status'],
                'note' => $validated['comment'] ?? null,
                'reviewer_id' => $reviewer->id,
            ]);

            $reviewer->increment($validated['status'] . '_products');
        });

        if ($validated['status'] === 'Approved') {
            if (! app()->runningUnitTests()) {
                AnalyzeProductWithAi::dispatch($product, true);
            }
        }

        return redirect()
            ->route('staff.verification-queue')
            ->with('status', 'Product status updated successfully.');
    }

    public function requestVerification(Request $request, Product $product): RedirectResponse
    {
        $user = $request->user();
        abort_unless($user && $user->status === 'distributor', 403);
        abort_unless($user->products()->whereKey($product->getKey())->exists(), 404);
        abort_unless($product->status === 'Doubtful', 403);

        $product->update(['status' => 'Verifying']);

        return redirect()
            ->route('distributor.analysis-history.review', $product)
            ->with('status', 'Product verification has started.');
    }
}
