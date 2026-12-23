@extends('bilingual.layout.layoutApp')

@section('title', __('Analysis History'))
@section('subtitle', __('View all your product verification records'))

@section('content')
    @include('bilingual.partials.distributorStats')

    <section class="card">
        <div class="card-head"><h2>{{ __('All Products') }}</h2></div>
        @if ($recentProducts->isEmpty())
            <p class="empty">{{ __('No recent submissions yet.') }}</p>
        @else
            <div class="table-wrap">
                <table>
                    <tr>
                        <th>{{ __('Product Name') }}</th>
                        <th>{{ __('Category') }}</th>
                        <th>{{ __('Date Submitted') }}</th>
                        <th>{{ __('Status') }}</th>
                        <th>{{ __('Action') }}</th>
                    </tr>
                    @foreach ($recentProducts as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->category ? __($product->category) : '-' }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td><x-bi.badge :status="$product->status" /></td>
                            <td><a class="button line table" href="{{ route('bi.distributor.analysis-history.review', $product) }}">{{ __('View') }}</a></td>
                        </tr>
                    @endforeach
                </table>
            </div>
        @endif
    </section>
@endsection
