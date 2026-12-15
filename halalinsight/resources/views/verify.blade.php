@extends('layout.layoutStaff')

<title>Product Verification</title>

@section('style')
@endsection

@section('content')
    <section>
        <a href="{{ route('staff.verification-queue') }}" class="nav-back {{ request()->routeIs('staff.verification-queue') ? 'active' : '' }}">🡰 Back to Verification Queue</a><br>
        <p style="margin-bottom: 0; font-size: 30px; font-weight: bold;">Product Verification</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">Review and verify doubtful ingredients</p>

        <div class="card-container3">
            <div class="card-container4">
                <div class="card2">
                    <h2 style="font-size: 21px; margin-bottom: 5%">Product Details</h2>
                    <dl class="product-details">
                        <dt style="font-size: 17px; font-weight: normal;">Product ID:</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->product_id }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">Product Name:</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->product_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">Company Name:</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->user->company_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">Submitted By:</dt>
                        <dd style="font-size: 15px; color: #575757;">{{ $product->user->first_name }} {{ $product->user->last_name }}</dd>

                        <dt style="font-size: 17px; font-weight: normal;">Submitted Date:</dt>
                        <dd style="font-size: 15px; color: #575757; margin-bottom: 2%">{{ $product->created_at->format('d/m/Y') }}</dd>
                    </dl>
                </div>

                <div class="card2">
                    <h2 style="font-size: 21px;">Uploaded Ingredient Image</h2>
                    <a href="{{ route('staff.verification-queue.image', $product) }}" target="_blank" rel="noopener">
                        <img class="ingredient-image" src="{{ route('staff.verification-queue.image', $product) }}" alt="Ingredient image for {{ $product->product_name }}">
                    </a>
                    <p style="margin-bottom: 2%; margin-top: 2%;" class="download";>
                        <a style="color: #fff; text-decoration: none; font-size: 15px;" href="{{ route('staff.verification-queue.image.download', $product) }}">Download Image</a>
                    </p>
                </div>
            </div>

            <div class="card-container4">
                <div class="card2" style="margin-top: 7%">
                    <h2 style="font-size: 21px;">Ingredient Analysis</h2>
                    <table>
                        <tr>
                            <th>Ingredient</th>
                            <th>Status</th>
                        </tr>
                        @foreach ($product->ingredient_results ?? [] as $ingredient)
                            <tr>
                                <td>{{ $ingredient['ingredient'] ?? '' }}</td>
                                <td style="color: {{ $ingredient['status'] === 'Doubtful' ? 'darkorange' : ($ingredient['status'] === 'Non-halal' ? 'darkred' : 'darkgreen') }};">
                                    {{ $ingredient['status'] ?? '' }}
                                </td>
                            </tr>
                        @endforeach
                    </table>
                    <br>
                </div>

                @if ($product->status === 'Verifying')
                    <div class="card2" style="margin-bottom: 15%">
                        <h2 style="font-size: 21px; margin-bottom: 10%;">Verification Decision</h2>
                        <form method="POST" action="{{ route('staff.verification-queue.review.update', $product) }}">
                            @csrf
                            <label for="comment" style="font-size: 17px; font-weight: normal;">Notes (optional):</label>
                            <textarea id="comment" name="comment" rows="4" placeholder="Add any comments or notes here..." maxlength="255"></textarea>
                            <br><br>
                            <button type="submit" name="status" value="Approved">Approve Product</button>
                            <button type="submit" name="status" value="Rejected" style="width: 100%">Reject Product</button>
                        </form>
                    </div>
                @else
                    <div class="card2" style="margin-bottom: 15%">
                        <h2 style="font-size: 21px;">Verification Decision</h2>
                        <p>This product is {{ $product->status }} and is not waiting for staff verification.</p>
                    </div>
                @endif
        </div>
    </section>
@endsection