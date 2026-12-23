<?php

// Bilingual (Thai / English) prototype.
// Everything lives under /bi so the original pages are not touched.
// Pages are copies in resources/views/bilingual, text comes from lang/th.json.
// Saving (login, upload, verify) still goes through the original controllers,
// we only send the user back to the /bi page afterwards.

use App\Http\Controllers\LoginController;
use App\Http\Controllers\ProductController;
use App\Http\Middleware\SetLocale;
use App\Models\Product;
use App\Services\ThaiTranslator;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Route;

Route::prefix('bi')->name('bi.')->middleware(SetLocale::class)->group(function () {

    // TH | EN switch
    Route::get('lang/{locale}', function (Request $request, string $locale) {
        abort_unless(in_array($locale, SetLocale::LANGUAGES, true), 404);
        $request->session()->put('locale', $locale);

        return redirect()->back(fallback: route('bi.home'));
    })->name('lang');

    // /bi sends each role to its own starting page
    Route::get('/', function (Request $request) {
        $user = $request->user();

        return match ($user?->status) {
            'distributor' => redirect()->route('bi.distributor.dashboard'),
            'staff' => redirect()->route('bi.staff.dashboard'),
            'admin' => redirect()->route('admin.dashboard'),
            default => redirect()->route('bi.login'),
        };
    })->name('home');

    Route::get('login', fn () => view('bilingual.login'))->name('login');
    Route::post('login', function (Request $request) {
        app(LoginController::class)->store($request);
        // start in the language of the role (distributor Thai, staff English), whatever the login page was showing
        $request->session()->forget('locale');

        return redirect()->route('bi.home');
    })->name('login.store');

    Route::get('register', fn () => view('bilingual.register'))->name('register');

    // ---------- Distributor (Thai side) ----------
    Route::prefix('distributor')->name('distributor.')->middleware('auth')->group(function () {
        Route::get('dashboard', function (Request $request) {
            abort_unless($request->user()->status === 'distributor', 403);
            $products = $request->user()->products();

            return view('bilingual.distributorDashboard', [
                'totalSubmitted' => $products->count(),
                'totalVerifying' => $products->clone()->where('status', 'Verifying')->count(),
                'totalApproved' => $products->clone()->where('status', 'Approved')->count(),
                'totalRejected' => $products->clone()->where('status', 'Rejected')->count(),
                'totalDoubtful' => $products->clone()->where('status', 'Doubtful')->count(),
                'recentProducts' => $products->clone()->orderByDesc('created_at')->orderByDesc('product_id')->take(3)->get(),
                'verifyingProducts' => $products->clone()->where('status', 'Verifying')->orderByDesc('created_at')->get(),
            ]);
        })->name('dashboard');

        Route::get('upload-product', function (Request $request) {
            abort_unless($request->user()->status === 'distributor', 403);

            $failures = DB::table('product_analysis_failures')
                ->where('user_id', $request->user()->id)
                ->orderBy('created_at')
                ->get();

            if ($failures->isNotEmpty()) {
                DB::table('product_analysis_failures')->whereIn('id', $failures->pluck('id'))->delete();
            }

            return view('bilingual.uploadProduct', ['aiFailures' => $failures]);
        })->name('upload-product');
        Route::post('upload-product', function (Request $request) {
            app(ProductController::class)->store($request);

            return redirect()->route('bi.distributor.upload-product');
        })->name('products.store');

        Route::get('analysis-history', function (Request $request) {
            abort_unless($request->user()->status === 'distributor', 403);
            $products = $request->user()->products();

            return view('bilingual.analysisHistory', [
                'totalSubmitted' => $products->count(),
                'totalVerifying' => $products->clone()->where('status', 'Verifying')->count(),
                'totalApproved' => $products->clone()->where('status', 'Approved')->count(),
                'totalRejected' => $products->clone()->where('status', 'Rejected')->count(),
                'totalDoubtful' => $products->clone()->where('status', 'Doubtful')->count(),
                'recentProducts' => $products->clone()->orderByDesc('created_at')->get(),
            ]);
        })->name('analysis-history');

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

            return view('bilingual.'.$view, ['product' => $product]);
        })->name('analysis-history.review');

        Route::post('analysis-history/{product}/verify', function (Request $request, Product $product) {
            app(ProductController::class)->requestVerification($request, $product);

            return redirect()->route('bi.distributor.analysis-history.review', $product);
        })->name('analysis-history.verify');

        // Thai text for the result page. When it is not ready yet, the queue translates it and the page asks again (202),
        // so a slow translation never blocks the website.
        Route::get('analysis-history/{product}/recommendation-th', function (Request $request, Product $product, ThaiTranslator $translator) {
            abort_unless($request->user()->products()->whereKey($product->getKey())->exists(), 404);
            $text = $translator->cachedRecommendation($product) ?? $translator->prepare($product)->cachedRecommendation($product);

            return response()->json(['text' => $text], $text === null ? 202 : 200);
        })->name('analysis-history.recommendation-th');

        Route::get('analysis-history/{product}/details-th', function (Request $request, Product $product, ThaiTranslator $translator) {
            abort_unless($request->user()->products()->whereKey($product->getKey())->exists(), 404);
            $details = $translator->cachedDetails($product) ?? $translator->prepare($product)->cachedDetails($product);

            return response()->json($details ?? (object) [], $details === null ? 202 : 200);
        })->name('analysis-history.details-th');

        Route::get('profile', function (Request $request) {
            abort_unless($request->user()->status === 'distributor', 403);

            return view('bilingual.distributorProfile');
        })->name('profile');
    });

    // ---------- Halal officer (English side) ----------
    Route::prefix('staff')->name('staff.')->middleware('auth')->group(function () {
        Route::get('dashboard', function (Request $request) {
            abort_unless($request->user()->status === 'staff', 403);
            $now = now();
            $reviewed = Product::with('user')->where('reviewer_id', $request->user()->id);
            $week = $reviewed->clone()->whereBetween('updated_at', [$now->copy()->subDays(7), $now]);

            return view('bilingual.staffDashboard', [
                'pendingVerification' => Product::with('user')->where('status', 'Verifying')->orderBy('created_at')->take(3)->get(),
                'totalPending' => Product::where('status', 'Verifying')->count(),
                'todayActivity' => $reviewed->clone()->whereBetween('updated_at', [$now->copy()->subHours(24), $now])->orderByDesc('updated_at')->get(),
                'weeklyUpdatedCount' => $week->count(),
                'weeklyApproved' => $week->clone()->where('status', 'Approved')->count(),
                'weeklyRejected' => $week->clone()->where('status', 'Rejected')->count(),
            ]);
        })->name('dashboard');

        Route::get('reviewed-products', function (Request $request) {
            abort_unless($request->user()->status === 'staff', 403);

            return view('bilingual.reviewedProducts', [
                'reviewed' => Product::with('user')->where('reviewer_id', $request->user()->id)->orderByDesc('created_at')->orderByDesc('updated_at')->get(),
            ]);
        })->name('reviewed-products');

        Route::get('profile', function (Request $request) {
            abort_unless($request->user()->status === 'staff', 403);

            return view('bilingual.staffProfile');
        })->name('profile');

        // English names for products that the distributor typed in Thai. The saved name is not changed.
        Route::get('product-names', function (Request $request, ThaiTranslator $translator) {
            abort_unless($request->user()->status === 'staff', 403);
            $ids = $request->validate(['products' => ['required', 'array', 'max:200'], 'products.*' => ['integer']])['products'];

            $thai = Product::whereKey($ids)->get()->filter(fn ($product) => preg_match('/\p{Thai}/u', $product->product_name));
            $thai->reject(fn ($product) => $translator->cachedEnglishName($product->product_name))->each(fn ($product) => $translator->prepare($product));
            $names = $thai->mapWithKeys(fn ($product) => [$product->product_id => $translator->cachedEnglishName($product->product_name)])->filter();

            return response()->json(['names' => (object) $names->all()], $names->count() < $thai->count() ? 202 : 200);
        })->name('product-names');

        Route::get('verification-queue', function (Request $request) {
            abort_unless($request->user()->status === 'staff', 403);

            return view('bilingual.verificationQueue', [
                'pendingVerification' => Product::with('user')->where('status', 'Verifying')->orderBy('created_at')->get(),
            ]);
        })->name('verification-queue');

        Route::get('verification-queue/{product}', function (Request $request, Product $product) {
            abort_unless($request->user()->status === 'staff', 403);

            return view('bilingual.verify', ['product' => $product->load('user')]);
        })->name('verification-queue.review');

        Route::post('verification-queue/{product}', function (Request $request, Product $product) {
            app(ProductController::class)->updateVerificationDecision($request, $product);

            return redirect()->route('bi.staff.verification-queue');
        })->name('verification-queue.review.update');
    });
});
