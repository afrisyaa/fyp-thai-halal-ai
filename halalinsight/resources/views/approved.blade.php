@extends('layout.layoutDistributor')

<title>Analysis History</title>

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
        <a href="{{ route('distributor.analysis-history') }}" class="nav-back {{ request()->routeIs('distributor.analysis-history') ? 'active' : '' }}">🡰 Back to Analysis History</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">Verification Result</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">AI analysis results  for {{ $product->product_name }}</p>

        <div class="card-container">
            <div class="card2" style="background-color: #00FF75; border: 1px solid #005b3b; padding-top: 0; padding-bottom: 0;">
                <dl class="product-details2">
                    <dt>
                        <h2>Halal {{ $product->status }}</h2>
                        <p style="color: #333; font-size: 17px;">All ingredients are verified for halal compliance.</p>
                    </dt>
                    <dd style="text-align: center;">
                        <h2>{{ number_format($product->market_analysis['marketability_score'] ?? 0, 1) }}%</h2>
                        <p style="color: #333; font-size: 17px;">Market Analysis</p>
                    </dd>
                </dl>
            </div>
        </div>

        <div class="card-container3">
            <div class="card-container4">
                <div class="card2">
                    <h2 style="font-size: 20px;">Marketability Analysis</h2>
                    <hr>
                    <div class="card-container">
                        <div class="card2" style="border: 1px solid #005b3b;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">Demand Score</p>
                            <p style="color: darkgreen; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['demand_score'] ?? 0, 1) }}%</p>
                        </div>
                        <div class="card2" style="border: 1px solid #0008ff;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">Sentiment Score</p>
                            <p style="color: darkblue; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['sentiment_score'] ?? 0, 1) }}%</p>
                        </div>
                    </div>
                    <div class="card-container">
                        <div class="card2" style="border: 1px solid #ff0000;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">Competition Score</p>
                            <p style="color: darkred; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['competition_score'] ?? 0, 1) }}%</p>
                        </div>
                        <div class="card2" style="border: 1px solid #ff8400;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">Trend Score</p>
                            <p style="color: darkorange; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['trend_score'] ?? 0, 1) }}%</p>
                        </div>
                    </div>
                </div>

                <div class="card2">
                    <h2 style="font-size: 21px;">Ingredient Image</h2>
                    <a href="{{ route('distributor.analysis-history.review.image', $product) }}" target="_blank" rel="noopener">
                        <img class="ingredient-image" src="{{ route('distributor.analysis-history.review.image', $product) }}" alt="Ingredient image for {{ $product->product_name }}">
                    </a>
                </div>

                <div class="card2">
                    <h2 style="font-size: 20px;">Ingredient Analysis</h2>
                    <hr>

                    <table>
                        <tr>
                            <th>Ingredient</th>
                            <th>Status</th>
                        </tr>
                        @foreach ($product->ingredient_results ?? [] as $ingredient)
                            <tr>
                                <td>{{ $ingredient['ingredient'] ?? '' }}</td>
                                <td style="color: {{ $ingredient['status'] === 'Doubtful' ? 'darkorange' : ($ingredient['status'] === 'Non-Halal' ? 'darkred' : 'darkgreen') }};">
                                    {{ $ingredient['status'] ?? '' }}
                                </td>
                            </tr>
                        @endforeach
                    </table>
                    <br>
                </div>
            </div>

            <div class="card-container4">
                <div class="card" style="margin-top: 8%;">
                    <h2>Price Suggestion</h2>
                    <hr>
                    <dl class="product-details" style="text-align: left;">
                        <dt>Category:</dt>
                        <dd>{{ $product->category }}</dd>

                        <dt>Price Range:</dt>
                        <dd>RM{{ $product->market_analysis['suggested_price_min'] ?? '' }} - RM{{ $product->market_analysis['suggested_price_max'] ?? '' }}</dd>
                    </dl>
                </div>

                <div class="card2" style="background-color: #F9F9F9; border: 1px solid #909090;">
                    <h2 style="text-align: center;">Reviewer Note:</h2>
                    <hr>
                    @if($product->note=="")
                        <p style="margin-bottom: 5%; text-align: center;">No note available from reviewer.</p>
                    @else
                        <p style="margin-bottom: 5%; text-align: justify;">{{ $product->note }}</p>
                    @endif
                </div>

                <div class="card2" style="background-color: #B9B9B9; border: 1px solid #909090;">
                    <h2 style="text-align: center;">AI Recommendations:</h2>
                    <hr>
                    <p style="margin-bottom: 5%; text-align: left; white-space: pre-line; line-height: 1.7;">{{ $product->recommendation }}</p>
                </div>
            </div>
        </div>
    </section>
@endsection