"""Known cancellation info for common subscription providers.

Used to prefill the guided one-tap cancel flow when a user's subscription
name matches a known provider. This is a static lookup table (no network
calls) so it works fully offline; a generic fallback covers anything
unmatched.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderInfo:
    category: str
    cancel_url: str
    cancel_instructions: str


KNOWN_PROVIDERS: dict[str, ProviderInfo] = {
    "netflix": ProviderInfo(
        "streaming",
        "https://www.netflix.com/cancelplan",
        "Account > Membership & Billing > Cancel Membership.",
    ),
    "spotify": ProviderInfo(
        "music",
        "https://www.spotify.com/account/subscription/",
        "Account Overview > Subscription > Cancel Premium.",
    ),
    "disney+": ProviderInfo(
        "streaming",
        "https://www.disneyplus.com/account/subscription",
        "Account > Subscription > Cancel Subscription.",
    ),
    "disney plus": ProviderInfo(
        "streaming",
        "https://www.disneyplus.com/account/subscription",
        "Account > Subscription > Cancel Subscription.",
    ),
    "hulu": ProviderInfo(
        "streaming",
        "https://secure.hulu.com/account/cancel",
        "Account > Your Subscription > Cancel.",
    ),
    "amazon prime": ProviderInfo(
        "shopping",
        "https://www.amazon.com/mc/pipelines/cancellation",
        "Account > Prime Membership > End Membership.",
    ),
    "youtube premium": ProviderInfo(
        "streaming",
        "https://www.youtube.com/paid_memberships",
        "Paid memberships > Manage membership > Deactivate.",
    ),
    "youtube music": ProviderInfo(
        "music",
        "https://www.youtube.com/paid_memberships",
        "Paid memberships > Manage membership > Deactivate.",
    ),
    "apple music": ProviderInfo(
        "music",
        "https://music.apple.com/account/subscriptions",
        "Settings > [Your Name] > Subscriptions > Apple Music > Cancel.",
    ),
    "apple tv+": ProviderInfo(
        "streaming",
        "https://tv.apple.com/settings",
        "Settings > [Your Name] > Subscriptions > Apple TV+ > Cancel.",
    ),
    "hbo max": ProviderInfo(
        "streaming",
        "https://play.max.com/settings/subscription",
        "Settings > Subscription > Cancel Subscription.",
    ),
    "max": ProviderInfo(
        "streaming",
        "https://play.max.com/settings/subscription",
        "Settings > Subscription > Cancel Subscription.",
    ),
    "playstation plus": ProviderInfo(
        "gaming",
        "https://www.playstation.com/en-us/support/subscriptions/cancel-ps-plus-membership/",
        "Account Management > Subscriptions > PlayStation Plus > Cancel.",
    ),
    "xbox game pass": ProviderInfo(
        "gaming",
        "https://account.microsoft.com/services",
        "Services & Subscriptions > Xbox Game Pass > Manage > Cancel.",
    ),
    "adobe creative cloud": ProviderInfo(
        "productivity",
        "https://account.adobe.com/plans",
        "Plans > Manage plan > Cancel plan.",
    ),
    "notion": ProviderInfo(
        "productivity",
        "https://www.notion.so/my-integrations",
        "Settings & Members > Plans > Downgrade / Cancel.",
    ),
    "dropbox": ProviderInfo(
        "productivity",
        "https://www.dropbox.com/account/billing",
        "Account > Billing > Cancel plan.",
    ),
    "icloud+": ProviderInfo(
        "cloud storage",
        "https://www.icloud.com/settings/",
        "Settings > [Your Name] > iCloud > Manage Storage > Downgrade Options.",
    ),
    "linkedin premium": ProviderInfo(
        "productivity",
        "https://www.linkedin.com/premium/subscriptions/",
        "My Premium > Manage subscription > Cancel subscription.",
    ),
    "chatgpt plus": ProviderInfo(
        "productivity",
        "https://chatgpt.com/#settings/Subscription",
        "Settings > Subscription > Manage my subscription > Cancel plan.",
    ),
    "gym membership": ProviderInfo(
        "fitness",
        "",
        "Most gyms require in-person or written cancellation notice; check your contract's notice period.",
    ),
}


def lookup_provider(name: str) -> ProviderInfo | None:
    return KNOWN_PROVIDERS.get(name.strip().lower())


GENERIC_CANCEL_INSTRUCTIONS = (
    "No known cancel link on file. Check the provider's app or website under "
    "Account/Settings > Subscription or Billing, or contact their support to cancel."
)
