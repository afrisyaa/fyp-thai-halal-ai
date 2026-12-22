<?php

namespace App\Http\Controllers;

use App\Models\Product;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;
use Illuminate\Validation\Rule;
use Illuminate\View\View;
use Symfony\Component\HttpFoundation\BinaryFileResponse;
use Throwable;

class AdminProductController extends Controller
{
    public function edit(Request $request, Product $product): View
    {
        abort_unless($request->user()->status === 'admin', 403);

        return view('editProduct', [
            'product' => $product->load('user'),
        ]);
    }

    public function image(Request $request, Product $product): BinaryFileResponse
    {
        abort_unless($request->user()->status === 'admin', 403);

        $disk = Storage::disk('public');
        abort_unless($disk->exists($product->ingredient_image), 404);

        $response = response()->file($disk->path($product->ingredient_image));
        $response->headers->set('Cache-Control', 'private, no-store, no-cache, must-revalidate, max-age=0');
        $response->headers->set('Pragma', 'no-cache');
        $response->headers->set('Expires', '0');

        return $response;
    }

    public function update(Request $request, Product $product): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);

        $validated = $request->validate([
            'product_name' => ['required', 'string', 'max:255'],
            'category' => [
                'required',
                'string',
                Rule::in(['Bread', 'Candy', 'Canned Food', 'Drinks', 'Frozen Food', 'Instant Food', 'Raw Meat', 'Snack']),
            ],
            'status' => [
                'required',
                'string',
                Rule::in(['Pending', 'Doubtful', 'Verifying', 'Approved', 'Rejected']),
            ],
            'note' => ['nullable', 'string', 'max:255'],
            'ingredient_image' => ['nullable', 'image', 'max:5120'],
        ]);

        $image = $validated['ingredient_image'] ?? null;
        unset($validated['ingredient_image']);

        $previousImagePath = $product->ingredient_image;
        $newImagePath = null;

        if ($image) {
            $newImagePath = $image->store('ingredient-images', 'public');

            if ($newImagePath === false) {
                abort(500, 'The ingredient image could not be saved.');
            }
        }

        try {
            $product->fill([
                'product_name' => $validated['product_name'],
                'category' => $validated['category'],
                'status' => $validated['status'],
                'note' => $validated['note'] ?? null,
            ]);

            if ($newImagePath !== null) {
                $product->ingredient_image = $newImagePath;
            }

            $product->save();
        } catch (Throwable $exception) {
            if ($newImagePath !== null) {
                Storage::disk('public')->delete($newImagePath);
            }

            throw $exception;
        }

        if ($newImagePath !== null && $previousImagePath !== $newImagePath) {
            Storage::disk('public')->delete($previousImagePath);
        }

        return redirect()
            ->route('admin.database-product')
            ->with('status', 'Product updated successfully.');
    }

    public function destroy(Request $request, Product $product): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);

        $imagePath = $product->ingredient_image;
        abort_unless($product->delete(), 500, 'The product could not be deleted.');

        $disk = Storage::disk('public');
        if ($disk->exists($imagePath) && ! $disk->delete($imagePath)) {
            abort(500, 'The product image could not be deleted.');
        }

        return redirect()
            ->route('admin.database-product')
            ->with('status', 'Product deleted successfully.');
    }
}
