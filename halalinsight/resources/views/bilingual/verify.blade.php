@extends('bilingual.layout.layoutApp')

@section('back')
    <a class="back" href="{{ route('bi.staff.verification-queue') }}"><x-bi.icon name="back" />{{ __('Back to Verification Queue') }}</a>
@endsection
@section('title', __('Product Verification'))
@section('subtitle', __('Review and verify doubtful ingredients'))

@section('content')
    @php
        $image = route('staff.verification-queue.image', $product);
        $doubtful = collect($product->ingredient_results ?? [])->filter(fn ($item) => strtolower($item['status'] ?? '') === 'doubtful')->count();
    @endphp
    @include('bilingual.partials.messages')

    <div class="result">
        <div class="stack">
            <section class="card">
                <div class="card-head"><h2>{{ __('Product Details') }}</h2><span class="small">{{ __('Product ID:') }} {{ $product->product_id }}</span></div>
                <dl class="card-body grid2 facts">
                    <div><dt>{{ __('Product Name') }}</dt><dd><x-bi.product-name :product="$product" both /></dd></div>
                    <div><dt>{{ __('Company Name') }}</dt><dd>{{ $product->user->company_name }}</dd></div>
                    <div><dt>{{ __('Submitted By:') }}</dt><dd>{{ $product->user->first_name }} {{ $product->user->last_name }}</dd></div>
                    <div><dt>{{ __('Date Submitted') }}</dt><dd>{{ $product->created_at->format('d/m/Y') }}</dd></div>
                    <div><dt>{{ __('Contact:') }}</dt><dd>{{ $product->user->phone_number }}<br>{{ $product->user->email }}</dd></div>
                </dl>
            </section>

            <section class="card">
                <div class="card-head">
                    <h2>{{ __('Uploaded Ingredient Image') }}</h2>
                    <a href="{{ route('staff.verification-queue.image.download', $product) }}"><x-bi.icon name="dl" />{{ __('Download Image') }}</a>
                </div>
                <a class="label-photo" href="{{ $image }}" target="_blank" rel="noopener">
                    <img src="{{ $image }}" alt="{{ __('Ingredient Image') }}: {{ $product->product_name }}">
                </a>
            </section>

            @include('bilingual.partials.ingredients')
        </div>

        <div class="stack">
            <section class="banner centre {{ $doubtful ? 'orange' : '' }}" style="margin: 0">
                <span class="tile {{ $doubtful ? 'orange' : '' }}"><x-bi.icon name="{{ $doubtful ? 'warn' : 'ok' }}" /></span>
                <h2 class="count">{{ $doubtful }}</h2>
                <h3>{{ __('Doubtful ingredients') }}</h3>
            </section>

            <section class="card">
                <div class="card-head"><h2>{{ __('Verification Decision') }}</h2></div>
                <div class="card-body">
                    @if ($product->status === 'Verifying')
                        <form method="POST" action="{{ route('bi.staff.verification-queue.review.update', $product) }}">
                            @csrf
                            <div class="field">
                                <label for="comment">{{ __('Notes (optional):') }}</label>
                                <textarea class="input" id="comment" name="comment" placeholder="{{ __('Add any comments or notes here...') }}" maxlength="255">{{ old('comment') }}</textarea>
                            </div>
                            <div class="stack" style="gap: 12px">
                                <button class="button wide" type="submit" name="status" value="Approved"><x-bi.icon name="ok" />{{ __('Approve Product') }}</button>
                                <button class="button red wide" type="submit" name="status" value="Rejected"><x-bi.icon name="x" />{{ __('Reject Product') }}</button>
                            </div>
                        </form>
                    @else
                        <p>{{ __('This product is :status and is not waiting for staff verification.', ['status' => __($product->status)]) }}</p>
                    @endif
                </div>
            </section>
        </div>
    </div>
@endsection
