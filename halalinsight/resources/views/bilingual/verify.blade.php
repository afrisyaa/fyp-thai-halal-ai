@extends('bilingual.layout.layoutStaff')

<title>{{ __('Product Verification') }}</title>

@section('style')
@endsection

@section('content')
    <section>
        <a href="{{ route('bi.staff.verification-queue') }}" class="nav-back">🡰 {{ __('Back to Verification Queue') }}</a><br>
        <p style="margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Product Verification') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('Review and verify doubtful ingredients') }}</p>

        <div class="card-container3">
            <div class="card-container4">
                <div class="card2">
                    <h2 style="font-size: 21px; margin-bottom: 5%">{{ __('Product Details') }}</h2>
                    <dl class="product-details">
                        <dt style="font-size: 17px; font-weight: normal;">{{ __('Product ID:') }}</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->product_id }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">{{ __('Product Name:') }}</dt>
                        <dd class="product-name" data-product="{{ $product->product_id }}" style="font-size: 15px; color: #575757;">{{ $product->product_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">{{ __('Company Name:') }}</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->user->company_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">{{ __('Submitted By:') }}</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->user->first_name }} {{ $product->user->last_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">{{ __('Submitted Date:') }}</dt>
                        <dd style="font-size: 15px; color: #575757; margin-bottom: 2%">{{ $product->created_at->format('d/m/Y') }}</dd>
                    </dl>
                </div>

                <div class="card2">
                    <h2 style="font-size: 21px;">{{ __('Uploaded Ingredient Image') }}</h2>
                    <a href="{{ route('staff.verification-queue.image', $product) }}" target="_blank" rel="noopener">
                        <img class="ingredient-image" src="{{ route('staff.verification-queue.image', $product) }}" alt="{{ __('Ingredient Image') }}: {{ $product->product_name }}">
                    </a>
                    <p style="margin-bottom: 2%; margin-top: 2%;" class="download">
                        <a style="color: #fff; text-decoration: none; font-size: 15px;" href="{{ route('staff.verification-queue.image.download', $product) }}">{{ __('Download Image') }}</a>
                    </p>
                </div>
            </div>

            <div class="card-container4">
                <div style="margin-top: 7%">
                    @include('bilingual.partials.ingredients')
                </div>

                @if ($product->status === 'Verifying')
                    <div class="card2" style="margin-bottom: 15%">
                        <h2 style="font-size: 21px; margin-bottom: 10%;">{{ __('Verification Decision') }}</h2>
                        <form method="POST" action="{{ route('bi.staff.verification-queue.review.update', $product) }}">
                            @csrf
                            <label for="comment" style="font-size: 17px; font-weight: normal;">{{ __('Notes (optional):') }}</label>
                            <textarea id="comment" name="comment" rows="4" placeholder="{{ __('Add any comments or notes here...') }}" maxlength="255"></textarea>
                            <br><br>
                            <button type="submit" name="status" value="Approved">{{ __('Approve Product') }}</button>
                            <button type="submit" name="status" value="Rejected" style="width: 100%">{{ __('Reject Product') }}</button>
                        </form>
                    </div>
                @else
                    <div class="card2" style="margin-bottom: 15%">
                        <h2 style="font-size: 21px;">{{ __('Verification Decision') }}</h2>
                        <p>{{ __('This product is :status and is not waiting for staff verification.', ['status' => __($product->status)]) }}</p>
                    </div>
                @endif
            </div>
        </div>
    </section>
@endsection
