<?php

namespace App\Jobs;

use App\Models\Product;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use Throwable;

class AnalyzeProductWithAi implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries = 3;

    public int $timeout = 150;

    public array $backoff = [10, 30];

    public function __construct(public Product $product, public bool $staffApproved = false)
    {
    }

    public function handle(): void
    {
        $disk = Storage::disk('public');

        try {
            $endpoint = $this->staffApproved ? '/market-analysis' : '/analyze';
            $payload = $this->staffApproved
                ? [
                    'product_name' => $this->product->product_name,
                    'ingredient_text' => $this->product->ingredient_text,
                    'ai_status' => $this->product->ai_status,
                    'staff_approved' => true,
                    'remarks' => $this->product->note ?? '',
                ]
                : [
                    'product_name' => $this->product->product_name,
                    'image_path' => $disk->path($this->product->ingredient_image),
                    'category' => $this->product->category,
                    'staff_approved' => false,
                ];

            $response = Http::timeout((int) config('ai.timeout'))
                ->acceptJson()
                ->post(rtrim((string) config('ai.base_url'), '/') . $endpoint, $payload);

            if (! $response->successful()) {
                throw new \RuntimeException(
                    'AI service returned HTTP ' . $response->status() . ': ' . $response->body()
                );
            }

            $data = $response->json();
            if ($this->staffApproved) {
                if (empty($data['category']) || empty($data['market_analysis']) || empty($data['recommendation']['text'])) {
                    throw new \UnexpectedValueException('AI service returned incomplete market-analysis results.');
                }

                $this->product->update([
                    'status' => 'Approved',
                    'workflow_status' => 'Completed',
                    'category' => $data['category'],
                    'market_analysis' => $data['market_analysis'],
                    'recommendation' => $data['recommendation']['text'],
                    'ai_error' => null,
                ]);

                return;
            }

            $aiStatus = $data['ai_status'] ?? null;

            if (! in_array($aiStatus, ['Halal', 'Non-Halal', 'Doubtful'], true)) {
                throw new \UnexpectedValueException('AI service returned an unsupported classification status.');
            }

            $status = match ($aiStatus) {
                'Halal' => 'Approved',
                'Non-Halal' => 'Rejected',
                'Doubtful' => 'Doubtful',
            };

            $this->product->update([
                'status' => $status,
                'raw_ocr_text' => $data['raw_ocr_text'] ?? null,
                'translated_text' => $data['translated_text'] ?? null,
                'ingredient_text' => $data['ingredient_text'] ?? null,
                'ingredient_results' => $data['ingredient_results'] ?? [],
                'ai_status' => $aiStatus,
                'workflow_status' => $status === 'Doubtful' ? 'Awaiting Verification' : 'Completed',
                'category' => $data['category'] ?? $this->product->category,
                'market_analysis' => $data['market_analysis'] ?? null,
                'recommendation' => $data['recommendation']['text'] ?? null,
                'ai_error' => null,
            ]);
        } catch (Throwable $exception) {
            $this->product->update([
                'workflow_status' => 'Failed',
                'ai_error' => mb_substr($exception->getMessage(), 0, 2000),
            ]);

            throw $exception;
        }
    }

    public function failed(?Throwable $exception): void
    {
        $product = Product::query()->find($this->product->getKey());

        if (! $product) {
            return;
        }

        $productId = $product->getKey();
        $userId = $product->user_id;
        $productName = $product->product_name;
        $imagePath = $product->ingredient_image;

        DB::transaction(function () use ($product, $userId, $productName): void {
            DB::table('product_analysis_failures')->insert([
                'user_id' => $userId,
                'product_name' => $productName,
                'created_at' => now(),
            ]);

            if (! $product->delete()) {
                throw new \RuntimeException('The failed product could not be deleted.');
            }
        });

        $disk = Storage::disk('public');
        if ($disk->exists($imagePath) && ! $disk->delete($imagePath)) {
            Log::error('Could not delete the ingredient image for a failed product analysis.', [
                'product_id' => $productId,
            ]);
        }

        Log::warning('AI analysis failed; product removed and distributor asked to upload again.', [
            'product_id' => $productId,
            'exception_type' => $exception ? get_class($exception) : null,
        ]);
    }
}
