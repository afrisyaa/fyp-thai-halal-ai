<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;
use Tests\TestCase;

class AdminPagesTest extends TestCase
{
    use RefreshDatabase;

    private const PAGES = ['dashboard', 'database-user', 'database-product', 'dataset-halal', 'dataset-ecode', 'dataset-items', 'dataset-reviews'];

    protected function setUp(): void
    {
        parent::setUp();

        // the dataset tables come from halalinsight.sql, there is no migration for them
        $tables = [
            'ecodes' => ['ecode', 'name', 'status'],
            'halal' => ['id', 'name', 'label'],
            'items' => ['id', 'product_title', 'brand_name', 'category_path'],
            'reviews' => ['id', 'review_content', 'category'],
        ];
        foreach ($tables as $table => $columns) {
            Schema::create($table, function (Blueprint $blueprint) use ($columns): void {
                foreach ($columns as $column) {
                    $blueprint->string($column)->nullable();
                }
            });
        }
    }

    public function test_every_admin_page_opens_when_empty_and_only_for_admins(): void
    {
        $this->actingAs(User::factory()->create(['status' => 'admin']));
        foreach (self::PAGES as $page) {
            $this->get(route("admin.$page"))->assertOk()->assertSee('bilingual.css');
        }

        $this->actingAs(User::factory()->create(['status' => 'staff']));
        foreach (self::PAGES as $page) {
            $this->get(route("admin.$page"))->assertForbidden();
        }
    }

    public function test_long_dataset_loads_in_parts_and_can_be_searched(): void
    {
        for ($i = 1; $i <= 60; $i++) {
            DB::table('ecodes')->insert(['ecode' => sprintf('E%03d', $i), 'name' => $i === 55 ? 'Carmine' : "Name $i", 'status' => $i === 55 ? 'haram' : 'halal']);
        }
        $this->actingAs(User::factory()->create(['status' => 'admin']));

        $this->get(route('admin.dataset-ecode'))->assertSee('E050')->assertDontSee('E051')->assertSee('Showing 50 of 60')->assertSee('page=2');
        $this->get(route('admin.dataset-ecode', ['page' => 2]))->assertSee('E051')->assertDontSee('E050')->assertSee('data-next=""', false);
        $this->get(route('admin.dataset-ecode', ['q' => 'carmine']))->assertSee('E055')->assertSee('Non-halal')->assertDontSee('E054');
        $this->get(route('admin.dataset-ecode', ['q' => 'nothing like this']))->assertSee('No records found.');
    }

    public function test_users_and_products_can_be_searched(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor', 'first_name' => 'Somchai', 'email' => 'somchai@example.com']);
        User::factory()->create(['status' => 'staff', 'first_name' => 'Aisyah', 'email' => 'aisyah@example.com']);
        $distributor->products()->create(['product_name' => 'Mango Snack', 'ingredient_image' => 'a.png']);
        $distributor->products()->create(['product_name' => 'Coconut Drink', 'ingredient_image' => 'b.png']);
        $this->actingAs(User::factory()->create(['status' => 'admin']));

        $this->get(route('admin.database-user', ['q' => 'somchai']))->assertSee('somchai@example.com')->assertDontSee('aisyah@example.com');
        $this->get(route('admin.database-product', ['q' => 'mango']))->assertSee('Mango Snack')->assertDontSee('Coconut Drink');
    }
}
