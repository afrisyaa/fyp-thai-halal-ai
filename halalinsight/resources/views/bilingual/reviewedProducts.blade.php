@extends('bilingual.layout.layoutStaff')

<title>{{ __('Reviewed Products') }}</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Reviewed Products') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('View verification history') }}</p>


        <div class="card-container">
            <div class="card2">
                <h2>{{ __('Review History') }}</h2>
                <hr>
                @if($reviewed->isEmpty())
                    <p style="color: #757575; font-size: 17px;">{{ __('No recent submissions yet.') }}</p>
                @else
                    <table>
                        <tr>
                            <th>{{ __('Product Name') }}</th>
                            <th>{{ __('Distributor Name') }}</th>
                            <th>{{ __('Company Name') }}</th>
                            <th>{{ __('Date Submitted') }}</th>
                            <th>{{ __('Date Reviewed') }}</th>
                            <th>{{ __('Status') }}</th>
                            <th>{{ __('Action') }}</th>
                        </tr>
                        @foreach($reviewed as $product)
                        <tr>
                            <td class="product-name" data-product="{{ $product->product_id }}">{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->user->company_name }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td>{{ $product->updated_at->format('d/m/Y') }}</td>
                            <td>{{ __($product->status) }}</td>
                            <td><a class="review-button" href="{{ route('bi.staff.verification-queue.review', $product) }}">{{ __('Review') }}</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
        </div>
    </section>
@endsection
