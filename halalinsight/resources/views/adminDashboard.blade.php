@extends('layout.layoutAdmin')

@section('title', 'Dashboard')
@section('subtitle', 'Manage the accounts, products and datasets')

@section('content')
    <div class="stats">
        @foreach ([
            ['shield', $halalTotal, 'Halal ingredient records', 'admin.dataset-halal'],
            ['tag', $ecodeTotal, 'E-codes', 'admin.dataset-ecode'],
            ['brief', $itemTotal, 'Market items', 'admin.dataset-items'],
            ['star', $reviewTotal, 'Customer reviews', 'admin.dataset-reviews'],
        ] as [$icon, $number, $label, $link])
            <div class="card stat">
                <a href="{{ route($link) }}" aria-label="Manage {{ $label }}">Manage</a>
                <span class="tile"><x-bi.icon :name="$icon" /></span>
                <h2>{{ number_format($number) }}</h2>
                <span class="muted">{{ $label }}</span>
            </div>
        @endforeach
    </div>

    <div class="stack">
        <div class="columns">
            <section class="card">
                <div class="card-head">
                    <h2>Users ({{ $userTotal }})</h2>
                    <a href="{{ route('admin.database-user') }}">Manage<x-bi.icon name="go" /></a>
                </div>
                <dl class="card-body pairs">
                    <div><dt>Distributors</dt><dd>{{ $userRoles['distributor'] ?? 0 }}</dd></div>
                    <div><dt>Halal officers</dt><dd>{{ $userRoles['staff'] ?? 0 }}</dd></div>
                    <div><dt>Admins</dt><dd>{{ $userRoles['admin'] ?? 0 }}</dd></div>
                </dl>
            </section>

            <section class="card">
                <div class="card-head">
                    <h2>Products ({{ $productTotal }})</h2>
                    <a href="{{ route('admin.database-product') }}">Manage<x-bi.icon name="go" /></a>
                </div>
                <div class="card-body">
                    @if ($productStatus->isEmpty())
                        <p class="muted">No products yet.</p>
                    @else
                        <div class="split">
                            @foreach ($productStatus as $status => $count)
                                <i class="{{ ['Approved' => 'green', 'Doubtful' => 'orange', 'Verifying' => 'orange', 'Rejected' => 'red'][$status] ?? '' }}" style="width: {{ $count / $productTotal * 100 }}%"></i>
                            @endforeach
                        </div>
                        <dl class="pairs">
                            @foreach ($productStatus as $status => $count)
                                <div><dt><x-bi.badge :status="$status" /></dt><dd>{{ $count }}</dd></div>
                            @endforeach
                        </dl>
                    @endif
                </div>
            </section>
        </div>

        <section class="card">
            <div class="card-head">
                <h2>Latest products</h2>
                <a href="{{ route('admin.database-product') }}">View All<x-bi.icon name="go" /></a>
            </div>
            @forelse ($latestProducts as $product)
                <div class="row">
                    <div>
                        <b>{{ $product->product_name }}</b>
                        <small>{{ $product->category ?? 'No category' }} &middot; {{ $product->created_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</small>
                    </div>
                    <x-bi.badge :status="$product->status" />
                </div>
            @empty
                <p class="empty">No products yet.</p>
            @endforelse
        </section>
    </div>
@endsection
