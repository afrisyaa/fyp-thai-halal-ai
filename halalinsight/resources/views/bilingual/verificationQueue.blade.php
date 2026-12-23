@extends('bilingual.layout.layoutStaff')

<title>{{ __('Verification Queue') }}</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    <section>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Verification Queue') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('Review products waiting for halal verification') }}</p>

        @if (session('status'))
            <p role="status" style="color: #2D7A5F; font-weight: bold;">{{ __(session('status')) }}</p>
        @endif

        <div class="card-container">
            <div class="card2">
                <h2>{{ __('Queue') }}</h2>
                <hr>
                @if($pendingVerification->isEmpty())
                    <p style="color: #757575; font-size: 17px;">{{ __('No pending verifications.') }}</p>
                @else
                    <table>
                        <tr>
                            <th>{{ __('Product Name') }}</th>
                            <th>{{ __('Distributor Name') }}</th>
                            <th>{{ __('Company Name') }}</th>
                            <th>{{ __('Date Submitted') }}</th>
                            <th>{{ __('Action') }}</th>
                        </tr>
                        @foreach($pendingVerification as $product)
                        <tr>
                            <td class="product-name" data-product="{{ $product->product_id }}">{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->user->company_name }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td><a class="review-button" href="{{ route('bi.staff.verification-queue.review', $product) }}">{{ __('Review') }}</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
        </div>
    </section>
@endsection
