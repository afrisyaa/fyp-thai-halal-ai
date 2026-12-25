<?php

use App\Http\Controllers\LoginController;
use App\Http\Controllers\AdminUserController;
use App\Http\Controllers\AdminProductController;
use App\Http\Controllers\AdminEcodeController;
use App\Http\Controllers\AdminHalalController;
use App\Http\Controllers\AdminItemController;
use App\Http\Controllers\AdminReviewController;
use App\Http\Controllers\DistributorProfileController;
use App\Http\Controllers\ProductController;
use App\Http\Controllers\RegisterController;
use App\Http\Controllers\StaffProfileController;
use App\Models\User;
use App\Models\Product;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Route;
use Illuminate\Support\Facades\Storage;

Route::get('login', function () {
    return view('login');
})->name('login');
Route::post('login', [LoginController::class, 'store'])->name('login.store');
Route::post('logout', [LoginController::class, 'destroy'])->name('logout');

Route::get('register', function () {
    return view('register');
})->name('register');
Route::post('register', [RegisterController::class, 'store'])->name('register.store');

Route::prefix('admin')->group(function () {
    // dataset tables: 50 rows at a time (more load on scroll), ?q= searches the given columns
    $searchTable = fn (Request $request, string $table, array $columns, string $order) => DB::table($table)
        ->when($request->query('q'), fn ($query, $q) => $query->whereAny($columns, 'like', "%$q%"))
        ->orderBy($order)
        ->paginate(50)
        ->withQueryString();

    Route::get('dashboard', function (Request $request) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('adminDashboard', [
            'userTotal' => User::count(),
            'userRoles' => User::toBase()->selectRaw('status, count(*) as total')->groupBy('status')->pluck('total', 'status'),
            'productTotal' => Product::count(),
            'productStatus' => Product::toBase()->selectRaw('status, count(*) as total')->groupBy('status')->orderBy('status')->pluck('total', 'status'),
            'latestProducts' => Product::orderByDesc('created_at')->orderByDesc('product_id')->take(4)->get(),
            'ecodeTotal' => DB::table('ecodes')->count(),
            'halalTotal' => DB::table('halal')->count(),
            'itemTotal' => DB::table('items')->count(),
            'reviewTotal' => DB::table('reviews')->count(),
        ]);
    })->middleware('auth')->name('admin.dashboard');

    Route::get('database-user', function (Request $request) {
        abort_unless($request->user()->status === 'admin', 403);

        $users = User::whereAny(['first_name', 'last_name', 'email', 'company_name'], 'like', '%'.$request->query('q').'%')
            ->orderBy('id')
            ->get();

        return view('databaseUser', [
            'staffTable' => $users->where('status', 'staff'),
            'distributorTable' => $users->where('status', 'distributor'),
        ]);
    })->middleware('auth')->name('admin.database-user');

    Route::get('database-user/{user}', [AdminUserController::class, 'edit'])
        ->middleware('auth')
        ->name('admin.database-user.edit');
    Route::patch('database-user/{user}', [AdminUserController::class, 'update'])
        ->middleware('auth')
        ->name('admin.database-user.edit.update');
    Route::delete('database-user/{user}', [AdminUserController::class, 'destroy'])
        ->middleware('auth')
        ->name('admin.database-user.edit.delete');

    Route::get('database-product', function (Request $request) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('databaseProduct', [
            'productTable' => Product::with('user')
                ->where(fn ($query) => $query->where('product_name', 'like', '%'.$request->query('q').'%')
                    ->orWhere('category', 'like', '%'.$request->query('q').'%'))
                ->orderByDesc('product_id')
                ->paginate(50)
                ->withQueryString(),
        ]);
    })->middleware('auth')->name('admin.database-product');

    Route::get('database-product/{product}', [AdminProductController::class, 'edit'])
        ->middleware('auth')
        ->name('admin.database-product.edit');
    Route::get('database-product/{product}/ingredient-image', [AdminProductController::class, 'image'])
        ->middleware('auth')
        ->name('admin.database-product.image');
    Route::patch('database-product/{product}', [AdminProductController::class, 'update'])
        ->middleware('auth')
        ->name('admin.database-product.edit.update');
    Route::delete('database-product/{product}', [AdminProductController::class, 'destroy'])
        ->middleware('auth')
        ->name('admin.database-product.edit.delete');

    Route::get('dataset-halal', function (Request $request) use ($searchTable) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('datasetHalal', [
            'halal' => $searchTable($request, 'halal', ['name'], 'id'),
        ]);
    })->middleware('auth')->name('admin.dataset-halal');
    Route::post('dataset-halal', [AdminHalalController::class, 'import'])
        ->middleware('auth')
        ->name('admin.dataset-halal.import');

    Route::get('dataset-ecode', function (Request $request) use ($searchTable) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('datasetEcode', [
            'ecodes' => $searchTable($request, 'ecodes', ['ecode', 'name'], 'ecode'),
        ]);
    })->middleware('auth')->name('admin.dataset-ecode');
    Route::post('dataset-ecode', [AdminEcodeController::class, 'import'])
        ->middleware('auth')
        ->name('admin.dataset-ecode.import');

    Route::get('dataset-items', function (Request $request) use ($searchTable) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('datasetItem', [
            'items' => $searchTable($request, 'items', ['product_title', 'brand_name', 'category_path'], 'id'),
        ]);
    })->middleware('auth')->name('admin.dataset-items');
    Route::post('dataset-items', [AdminItemController::class, 'import'])
        ->middleware('auth')
        ->name('admin.dataset-items.import');

    Route::get('dataset-reviews', function (Request $request) use ($searchTable) {
        abort_unless($request->user()->status === 'admin', 403);

        return view('datasetReview', [
            'reviews' => $searchTable($request, 'reviews', ['review_content', 'category'], 'id'),
        ]);
    })->middleware('auth')->name('admin.dataset-reviews');
    Route::post('dataset-reviews', [AdminReviewController::class, 'import'])
        ->middleware('auth')
        ->name('admin.dataset-reviews.import');
});

Route::prefix('staff')->group(function () {
    Route::get('dashboard', function (Request $request) {
        abort_unless($request->user()->status === 'staff', 403);

        $now = now();

        return view('staffDashboard', [
            'pendingVerification' => Product::with('user')->where('status', 'Verifying')->orderBy('created_at')->take(3)->get(),
            'totalPending' => Product::where('status', 'Verifying')->count(),
            'todayActivity' => Product::with('user')->where('reviewer_id', $request->user()->id)
                ->whereBetween('updated_at', [$now->copy()->subHours(24), $now])->orderByDesc('updated_at')->get(),
            'weeklyUpdatedCount' => Product::where('reviewer_id', $request->user()->id)
                ->whereBetween('updated_at', [$now->copy()->subDays(7), $now])->count(),
        ]);
    })->middleware('auth')->name('staff.dashboard');

    Route::get('verification-queue', function (Request $request) {
        abort_unless($request->user()->status === 'staff', 403);

        return view('verificationQueue', [
            'pendingVerification' => Product::with('user')->where('status', 'Verifying')->orderBy('created_at')->get(),
        ]);
    })->middleware('auth')->name('staff.verification-queue');

    Route::get('verification-queue/{product}', function (Request $request, Product $product) {
        abort_unless($request->user()->status === 'staff', 403);

        return view('verify', [
            'product' => $product->load('user'),
        ]);
    })->middleware('auth')->name('staff.verification-queue.review');
    Route::post('verification-queue/{product}', [ProductController::class, 'updateVerificationDecision'])
        ->middleware('auth')
        ->name('staff.verification-queue.review.update');

    Route::get('verification-queue/{product}/ingredient-image', function (Request $request, Product $product) {
        abort_unless($request->user()->status === 'staff', 403);

        $disk = Storage::disk('public');
        abort_unless($disk->exists($product->ingredient_image), 404);

        return response()->file($disk->path($product->ingredient_image));
    })->middleware('auth')->name('staff.verification-queue.image');

    Route::get('verification-queue/{product}/ingredient-image/download', function (Request $request, Product $product) {
        abort_unless($request->user()->status === 'staff', 403);

        $disk = Storage::disk('public');
        abort_unless($disk->exists($product->ingredient_image), 404);

        return response()->download(
            $disk->path($product->ingredient_image),
            basename($product->ingredient_image)
        );
    })->middleware('auth')->name('staff.verification-queue.image.download');

    Route::get('reviewed-products', function (Request $request) {
        abort_unless($request->user()->status === 'staff', 403);

        return view('reviewedProducts', [
            'reviewed' => Product::with('user')->where('reviewer_id', $request->user()->id)->orderByDesc('created_at')->orderByDesc('updated_at')->get(),
        ]);
    })->middleware('auth')->name('staff.reviewed-products');

    Route::get('profile', function (Request $request) {
        abort_unless($request->user()->status === 'staff', 403);

        return view('staffProfile');
    })->middleware('auth')->name('staff.profile');
    Route::patch('profile', [StaffProfileController::class, 'update'])
        ->middleware('auth')
        ->name('staff.profile.update');
});

Route::prefix('distributor')->group(function () {
    Route::get('dashboard', function (Request $request) {
        abort_unless($request->user()->status === 'distributor', 403);

        $products = $request->user()->products();

        return view('distributorDashboard', [
            'totalSubmitted' => $products->count(),
            'totalVerifying' => $products->clone()->where('status', 'Verifying')->count(),
            'totalApproved' => $products->clone()->where('status', 'Approved')->count(),
            'totalRejected' => $products->clone()->where('status', 'Rejected')->count(),
            'totalDoubtful' => $products->clone()->where('status', 'Doubtful')->count(),
            'recentProducts' => $products->clone()->orderByDesc('created_at')->orderByDesc('product_id')->take(3)->get(),
            'verifyingProducts' => $products->clone()->where('status', 'Verifying')->orderByDesc('created_at')->get(),
        ]);
    })->middleware('auth')->name('distributor.dashboard');

    Route::get('upload-product', function (Request $request) {
        abort_unless($request->user()->status === 'distributor', 403);

        $failures = DB::table('product_analysis_failures')
            ->where('user_id', $request->user()->id)
            ->orderBy('created_at')
            ->get();

        if ($failures->isNotEmpty()) {
            DB::table('product_analysis_failures')
                ->whereIn('id', $failures->pluck('id'))
                ->delete();
        }

        return view('uploadProduct', ['aiFailures' => $failures]);
    })->middleware('auth')->name('distributor.upload-product');
    Route::post('upload-product', [ProductController::class, 'store'])
        ->middleware('auth')
        ->name('distributor.products.store');

    Route::get('analysis-history', function (Request $request) {
        abort_unless($request->user()->status === 'distributor', 403);

        $products = $request->user()->products();

        return view('analysisHistory', [
            'totalSubmitted' => $products->count(),
            'totalVerifying' => $products->clone()->where('status', 'Verifying')->count(),
            'totalApproved' => $products->clone()->where('status', 'Approved')->count(),
            'totalRejected' => $products->clone()->where('status', 'Rejected')->count(),
            'totalDoubtful' => $products->clone()->where('status', 'Doubtful')->count(),
            'recentProducts' => $products->clone()->orderByDesc('created_at')->take(5)->get(),
        ]);
    })->middleware('auth')->name('distributor.analysis-history');

    Route::get('analysis-history/{product}/review', function (Request $request, Product $product) {
        abort_unless($request->user()->status === 'distributor', 403);
        abort_unless($request->user()->products()->whereKey($product->getKey())->exists(), 404);

        $view = [
            'pending' => 'pending',
            'doubtful' => 'doubtful',
            'verifying' => 'doubtful',
            'approved' => 'approved',
            'rejected' => 'rejected',
        ][strtolower($product->status)] ?? null;

        abort_if($view === null, 404);

        return view($view, ['product' => $product]);
    })->middleware('auth')->name('distributor.analysis-history.review');

    Route::get('analysis-history/{product}/review/ingredient-image', function (Request $request, Product $product) {
        abort_unless($request->user()->status === 'distributor', 403);

        $disk = Storage::disk('public');
        abort_unless($disk->exists($product->ingredient_image), 404);

        return response()->file($disk->path($product->ingredient_image));
    })->middleware('auth')->name('distributor.analysis-history.review.image');

    Route::post('analysis-history/{product}/verify', [ProductController::class, 'requestVerification'])
        ->middleware('auth')
        ->name('distributor.analysis-history.verify');

    Route::get('profile', function (Request $request) {
        abort_unless($request->user()->status === 'distributor', 403);

        $products = $request->user()->products();

        return view('distributorProfile', [
        ]);
    })->middleware('auth')->name('distributor.profile');
    Route::patch('profile', [DistributorProfileController::class, 'update'])
        ->middleware('auth')
        ->name('distributor.profile.update');
});

// Bilingual (Thai / English) prototype, all pages under /bi
require __DIR__.'/bilingual.php';
