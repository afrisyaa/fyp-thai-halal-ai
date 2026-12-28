<?php

namespace Tests\Feature;

use App\Jobs\TranslateProductToThai;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Queue;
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
        // the page shows the Thai text at once, without asking for it
        $this->get(route('bi.distributor.analysis-history.review', $product))->assertOk()->assertSee('recommendation-note')
            ->assertSee('คำแนะนำ')->assertDontSee('not translated');

        $this->actingAs(User::factory()->create(['status' => 'distributor']))->get($url)->assertNotFound();
    }

    public function test_failed_translation_is_not_saved(): void
    {
        Http::fake(['*/translate-recommendation' => Http::response([], 502)]);
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg',
            'status' => 'Approved', 'recommendation' => 'Other advice']);

        $this->actingAs($owner)->get(route('bi.distributor.analysis-history.recommendation-th', $product))->assertStatus(202);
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

    public function test_login_starts_in_the_language_of_the_role(): void
    {
        foreach (['distributor' => ['en', 'th'], 'staff' => ['th', 'en']] as $role => [$loginPage, $expected]) {
            $user = User::factory()->create(['status' => $role, 'password' => 'secret-password']);
            $this->get(route('bi.lang', $loginPage));
            $this->post(route('bi.login.store'), ['email' => $user->email, 'password' => 'secret-password'])->assertRedirect(route('bi.home'));
            $this->get(route("bi.$role.dashboard"))->assertOk()->assertSee('<html lang="'.$expected.'">', false);

            // the switch still works after login
            $this->get(route('bi.lang', $loginPage));
            $this->get(route("bi.$role.dashboard"))->assertSee('<html lang="'.$loginPage.'">', false);
            $this->post(route('logout'));
        }
    }

    public function test_a_missing_translation_is_queued_once_and_does_not_block_the_page(): void
    {
        Queue::fake();
        Http::fake();
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'ชาเย็น', 'ingredient_image' => 'x.jpg', 'status' => 'Approved',
            'recommendation' => 'Waiting advice', 'ingredient_results' => [['ingredient' => 'salt', 'status' => 'Halal']]]);

        $this->actingAs($owner)->get(route('bi.distributor.analysis-history.recommendation-th', $product))->assertStatus(202);
        $this->get(route('bi.distributor.analysis-history.details-th', $product))->assertStatus(202);
        $this->actingAs(User::factory()->create(['status' => 'staff']))
            ->get(route('bi.staff.product-names', ['products' => [$product->product_id]]))->assertStatus(202);
        Queue::assertPushed(TranslateProductToThai::class, 1);
        Http::assertNothingSent();
    }

    public function test_result_page_shows_the_scores_and_the_four_parts_of_the_recommendation(): void
    {
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg', 'status' => 'Approved', 'category' => 'Drinks',
            'market_analysis' => ['demand_score' => 89.77, 'competition_score' => 20, 'marketability_score' => 76.98],
            'recommendation' => "1. Halal screening status: Part one\n2. Market opportunity analysis: Part two\n3. Business recommendation: Part three\n"
                ."4. Suggested market strategy: Part four\n5. Suitability for Malaysian halal market: Suitable\n\nDisclaimer"]);
        $url = route('bi.distributor.analysis-history.review', $product);

        $this->get(route('bi.lang', 'en'));
        $this->actingAs($owner)->get($url)->assertOk()->assertSee('77.0%')->assertSee('89.8%')->assertSee('Suitable')
            ->assertSee('<p data-part="4">Part four</p>', false)->assertDontSee('Halal screening status: Part one');
        $this->get(route('bi.lang', 'th'));
        $this->get($url)->assertSee('โอกาสทางการตลาด')->assertSee('เหมาะสม');

        // another text format is still shown as one text
        $product->update(['recommendation' => 'Free text']);
        $this->get($url)->assertOk()->assertSee('Free text');
    }

    public function test_every_product_status_opens_in_both_languages(): void
    {
        $owner = User::factory()->create(['status' => 'distributor']);
        $staff = User::factory()->create(['status' => 'staff']);
        foreach (['en', 'th'] as $language) {
            foreach (['Pending', 'Doubtful', 'Verifying', 'Approved', 'Rejected'] as $status) {
                $product = $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg', 'status' => $status]);
                $this->get(route('bi.lang', $language));
                $this->actingAs($owner)->get(route('bi.distributor.analysis-history.review', $product))->assertOk();
                $this->actingAs($staff)->get(route('bi.staff.verification-queue.review', $product))->assertOk();
            }
            foreach (['dashboard', 'upload-product', 'analysis-history', 'profile'] as $page) {
                $this->actingAs($owner)->get(route("bi.distributor.$page"))->assertOk();
            }
        }
    }

    public function test_weekly_performance_counts_approved_and_rejected_separately(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $owner = User::factory()->create(['status' => 'distributor']);
        foreach (['Approved', 'Approved', 'Rejected'] as $status) {
            $owner->products()->create(['product_name' => 'Tea', 'ingredient_image' => 'x.jpg', 'status' => $status, 'reviewer_id' => $staff->id]);
        }

        $this->actingAs($staff)->get(route('bi.staff.dashboard'))->assertOk()
            ->assertViewHas('weeklyUpdatedCount', 3)->assertViewHas('weeklyApproved', 2)->assertViewHas('weeklyRejected', 1);
    }

    public function test_officer_lists_use_english_and_the_review_page_shows_both_names(): void
    {
        Cache::forever('typhoon-name-en:'.hash('sha256', 'ชาไทย'), 'Thai tea');
        $product = User::factory()->create(['status' => 'distributor'])->products()
            ->create(['product_name' => 'ชาไทย', 'ingredient_image' => 'x.jpg', 'status' => 'Verifying']);

        $this->get(route('bi.lang', 'en'));
        $this->actingAs(User::factory()->create(['status' => 'staff']));
        $this->get(route('bi.staff.verification-queue'))->assertSee('>Thai tea</span>', false);
        $this->get(route('bi.staff.verification-queue.review', $product))->assertSee('Thai tea<small lang="th">ชาไทย</small>', false);
    }

    public function test_only_the_officer_sees_why_the_ai_review_decided(): void
    {
        $owner = User::factory()->create(['status' => 'distributor']);
        $product = $owner->products()->create(['product_name' => 'Chili dip', 'ingredient_image' => 'x.jpg', 'status' => 'Verifying',
            'ingredient_results' => [['ingredient' => 'msg', 'status' => 'Halal', 'source' => 'llm_cleared', 'llm_reason' => 'Made by fermentation. Risk: unclear source. Check: Ask the maker.'],
                ['ingredient' => 'sugar', 'status' => 'Halal', 'source' => 'known_halal:sugar'],
                ['ingredient' => 'pork', 'status' => 'Doubtful', 'source' => 'outside_list:keyword:pork']]]);

        $this->get(route('bi.lang', 'en'));
        $this->actingAs(User::factory()->create(['status' => 'staff']))
            ->get(route('bi.staff.verification-queue.review', $product))
            ->assertSeeInOrder(['How it was checked', 'AI review', 'Made by fermentation.', 'Unclear source.', 'What to check', 'Ask the maker.'])
            ->assertSee('Matched "sugar" in our list of known halal ingredients.')
            ->assertSee('Found outside the ingredient list. Matched "pork" in our list of haram and doubtful words.');

        $product->update(['status' => 'Doubtful']);
        $this->actingAs($owner)->get(route('bi.distributor.analysis-history.review', $product))
            ->assertOk()->assertSee('msg')->assertDontSee('Made by fermentation.')->assertDontSee('How it was checked');
    }
}
