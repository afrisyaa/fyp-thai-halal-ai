<?php

namespace Tests\Feature;

use App\Jobs\TranslateProductToThai;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class BilingualTest extends TestCase
{
    use RefreshDatabase;

    public function test_logout_returns_to_the_bilingual_login_and_keeps_the_language(): void
    {
        $this->actingAs(User::factory()->create(['status' => 'distributor']));
        $this->get(route('bi.lang', 'th'));

        $this->post(route('logout'))->assertRedirect(route('bi.login'));
        $this->assertGuest();
        $this->get(route('bi.login'))->assertOk()->assertSee('เข้าสู่ระบบ');
    }

    public function test_original_pages_send_bilingual_users_back_to_the_bilingual_copy(): void
    {
        $this->get(route('bi.login'))->assertOk();
        $this->get(route('login'))->assertRedirect(route('bi.login'));

        $this->actingAs(User::factory()->create(['status' => 'staff']));
        $this->get(route('staff.verification-queue'))->assertRedirect(route('bi.staff.verification-queue'));
        $this->get(route('staff.dashboard'))->assertRedirect(route('bi.staff.dashboard'));
        $this->get(route('admin.dashboard'))->assertForbidden();
    }

    public function test_message_after_register_survives_the_extra_redirect(): void
    {
        $this->get(route('bi.login'));
        session()->flash('status', 'Account created.');

        $this->followingRedirects()->get(route('login'))->assertSee('Account created.');
    }

    public function test_users_who_never_open_bi_keep_the_original_pages(): void
    {
        $this->get(route('login'))->assertOk();
        $this->actingAs(User::factory()->create(['status' => 'distributor']));
        $this->post(route('logout'))->assertRedirect(route('login'));
    }

    public function test_new_pages_open_in_thai(): void
    {
        $this->get(route('bi.lang', 'th'));
        $this->get(route('bi.register'))->assertOk()->assertSee('สมัครสมาชิก')->assertDontSee('Company Address');

        $this->actingAs(User::factory()->create(['status' => 'distributor']));
        $this->get(route('bi.distributor.profile'))->assertOk()->assertSee('ตั้งค่าโปรไฟล์');

        $this->actingAs(User::factory()->create(['status' => 'staff']));
        foreach (['dashboard', 'reviewed-products', 'profile'] as $page) {
            $this->get(route("bi.staff.$page"))->assertOk()->assertSee('โปรไฟล์');
        }
    }

    public function test_form_errors_and_saved_profile_message_are_in_thai(): void
    {
        $this->get(route('bi.lang', 'th'));
        $this->from(route('bi.register'))->followingRedirects()->post(route('register.store'), [])
            ->assertSee('กรุณากรอกชื่อบริษัท');

        foreach (['distributor', 'staff'] as $role) {
            $user = User::factory()->create(['status' => $role]);
            $this->actingAs($user)->followingRedirects()->patch(route("$role.profile.update"), [
                'section' => 'personal', 'first_name' => 'Som', 'last_name' => 'Chai', 'email' => $user->email,
            ])->assertSee('อัปเดตข้อมูลส่วนตัวเรียบร้อยแล้ว');
        }
        $this->get(route('bi.staff.profile'))->assertSee('name="section" value="personal"', false);
    }

    public function test_thai_recommendation_is_translated_once_and_only_for_the_owner(): void
    {
        Http::fake(['*/translate-recommendation' => Http::response(['text' => 'คำแนะนำ'])]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg',
            'status' => 'Approved', 'recommendation' => 'Advice']);
        $url = route('bi.distributor.analysis-history.recommendation-th', $product);

        $this->actingAs($owner)->get($url)->assertOk()->assertJson(['text' => 'คำแนะนำ']);
        $this->get($url)->assertOk();
        Http::assertSentCount(1);
        $this->get(route('bi.distributor.analysis-history.review', $product))->assertOk()->assertSee('recommendation-note');

        $this->actingAs(User::factory()->create(['status' => 'distributor']))->get($url)->assertNotFound();
    }

    public function test_failed_translation_is_not_saved(): void
    {
        Http::fake(['*/translate-recommendation' => Http::response([], 502)]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg',
            'status' => 'Approved', 'recommendation' => 'Other advice']);

        $this->actingAs($owner)->get(route('bi.distributor.analysis-history.recommendation-th', $product))->assertStatus(502);
        $this->assertNull(Cache::get('typhoon-recommendation-th:'.hash('sha256', 'Other advice')));
    }

    public function test_ingredients_and_note_are_translated_without_changing_the_saved_data(): void
    {
        $details = ['ingredients' => ['salt' => 'เกลือ'], 'note' => 'ผ่าน'];
        Http::fake(['*/translate-product' => Http::response($details)]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg', 'status' => 'Approved',
            'note' => 'Fine', 'ingredient_results' => [['ingredient' => 'salt', 'status' => 'Halal']]]);
        $url = route('bi.distributor.analysis-history.details-th', $product);

        $this->actingAs($owner)->get($url)->assertOk()->assertJson($details);
        $this->get($url)->assertOk();
        Http::assertSentCount(1);
        $this->assertSame('salt', $product->fresh()->ingredient_results[0]['ingredient']);
        $this->assertSame('Fine', $product->fresh()->note);

        $this->actingAs(User::factory()->create(['status' => 'distributor']))->get($url)->assertNotFound();
    }

    public function test_staff_get_an_english_name_for_thai_products_only(): void
    {
        Http::fake(['*/translate-names' => Http::response(['names' => ['ชาไทย' => 'Thai tea']])]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $make = fn ($name) => $owner->products()->create(['product_name' => $name, 'ingredient_image' => 'x.jpg', 'status' => 'Verifying']);
        [$thai, $english] = [$make('ชาไทย'), $make('Green Tea')];
        $url = route('bi.staff.product-names', ['products' => [$thai->product_id, $english->product_id]]);

        $this->actingAs(User::factory()->create(['status' => 'staff']));
        $this->get(route('bi.staff.verification-queue'))->assertOk()->assertSee('ชาไทย')->assertSee('product-name');
        $this->get($url)->assertOk()->assertExactJson(['names' => [$thai->product_id => 'Thai tea']]);
        $this->get($url)->assertOk();
        Http::assertSentCount(1);
        $this->assertSame('ชาไทย', $thai->fresh()->product_name);

        $this->actingAs($owner)->get($url)->assertForbidden();
    }

    public function test_background_job_prepares_the_text_before_the_page_opens(): void
    {
        Http::fake(['*/translate-product' => Http::response(['ingredients' => ['salt' => 'เกลือ'], 'note' => null]),
            '*/translate-recommendation' => Http::response(['text' => 'คำแนะนำ']),
            '*/translate-names' => Http::response(['names' => ['ชาไทย' => 'Thai tea']])]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'ชาไทย', 'ingredient_image' => 'x.jpg', 'status' => 'Approved',
            'recommendation' => 'Advice', 'ingredient_results' => [['ingredient' => 'salt', 'status' => 'Halal']]]);

        TranslateProductToThai::dispatchSync($product->product_id);
        Http::assertSentCount(3);

        $this->actingAs($owner)->get(route('bi.distributor.analysis-history.recommendation-th', $product))->assertOk();
        $this->get(route('bi.distributor.analysis-history.details-th', $product))->assertOk();
        Http::assertSentCount(3);
    }
}
