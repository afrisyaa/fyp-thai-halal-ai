{{-- Product list for the halal officer. $reviewed = true adds the review date and the status --}}
@php($reviewed ??= false)
<div class="table-wrap">
    <table>
        <tr>
            <th>{{ __('Product Name') }}</th>
            <th>{{ __('Distributor Name') }}</th>
            <th>{{ __('Company Name') }}</th>
            <th>{{ __('Date Submitted') }}</th>
            @if ($reviewed)
                <th>{{ __('Date Reviewed') }}</th>
                <th>{{ __('Status') }}</th>
            @endif
            <th>{{ __('Action') }}</th>
        </tr>
        @foreach ($products as $product)
            <tr>
                <td><x-bi.product-name :product="$product" /></td>
                <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                <td>{{ $product->user->company_name }}</td>
                <td>{{ $product->created_at->format('d/m/Y') }}</td>
                @if ($reviewed)
                    <td>{{ $product->updated_at->format('d/m/Y') }}</td>
                    <td><x-bi.badge :status="$product->status" /></td>
                @endif
                <td><a class="button line table" href="{{ route('bi.staff.verification-queue.review', $product) }}">{{ __($reviewed ? 'View' : 'Review') }}</a></td>
            </tr>
        @endforeach
    </table>
</div>
