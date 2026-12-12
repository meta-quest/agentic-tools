# Architecture Patterns for PSDK Integration

Common patterns for integrating Horizon Platform SDK into Android/Kotlin apps. These patterns complement the API-specific reference files.

## Contents
- [Service Connection Lifecycle](#service-connection-lifecycle)
- [ViewModel Integration](#viewmodel-integration)
- [Coroutine Scoping](#coroutine-scoping)
- [Dependency Injection (Hilt)](#dependency-injection-hilt)
- [Compose UI Integration](#compose-ui-integration)
- [Entitlement Failure Pattern](#entitlement-failure-pattern)

## Service Connection Lifecycle

`HorizonServiceConnection.connect()` must be called before any SDK operation. Place it in the `Application` or main `Activity`:

### Application-Level (Recommended)

```kotlin
class MyApp : Application() {
    override fun onCreate() {
        super.onCreate()
        val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
        HorizonServiceConnection.connect(APP_ID, applicationContext, scope)
    }
}
```

### Activity-Level

```kotlin
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        HorizonServiceConnection.connect(APP_ID, applicationContext, lifecycleScope)
    }
}
```

**Key considerations:**
- Call `connect()` once — multiple calls are safe but unnecessary
- The `CoroutineScope` passed to `connect()` controls the service connection lifetime
- Using `lifecycleScope` ties the connection to the Activity lifecycle
- Using a `SupervisorJob()` scope in `Application` keeps it alive app-wide

## ViewModel Integration

PSDK clients are lightweight and can be instantiated in ViewModels:

```kotlin
class LeaderboardViewModel : ViewModel() {
    private val leaderboards = Leaderboards()

    private val _scores = MutableStateFlow<List<LeaderboardEntry>>(emptyList())
    val scores: StateFlow<List<LeaderboardEntry>> = _scores.asStateFlow()

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error.asStateFlow()

    fun loadScores(leaderboardName: String) {
        viewModelScope.launch {
            try {
                // Paged: scope first. limit (10) is a page size, so "top 10" is the first page only
                // (initialPage() from horizon.core.android.common.pagination.ext); collectAll() would walk the whole board.
                val results = leaderboards.getEntries(viewModelScope, leaderboardName, 10, LeaderboardFilterType.None, LeaderboardStartAt.Top)
                results.initialPage()
                _scores.value = results.getFetchedPages().flatMap { it.contents }
            } catch (e: PageFetchException) {
                _error.value = "Failed to load scores: ${(e.cause as? LeaderboardsException)?.code}"
            }
        }
    }
}
```

**Pattern notes:**
- Instantiate PSDK clients as ViewModel properties (they are stateless wrappers)
- Use `viewModelScope.launch {}` for all SDK calls (auto-cancelled on ViewModel clear)
- Expose results via `StateFlow` for Compose or `LiveData` for Views
- Catch package-specific exceptions (e.g., `LeaderboardsException`, `IapException`) around suspend calls, and `PageFetchException` around paged calls

## Coroutine Scoping

Most PSDK API methods are `suspend` functions; paged methods instead take a `CoroutineScope` and return `PagedResults`. Choose the right scope:

| Scope | Use When | Lifecycle |
|-------|----------|-----------|
| `viewModelScope` | UI-triggered operations (load scores, unlock achievements) | Cancelled when ViewModel is cleared |
| `lifecycleScope` | Activity/Fragment-bound work (service connection) | Cancelled when lifecycle is destroyed |
| `CoroutineScope(SupervisorJob())` | App-level background work | Must be manually cancelled |

### Error Handling Pattern

```kotlin
import horizon.core.android.common.HzPlatformSdkException
import horizon.platform.leaderboards.enums.LeaderboardsStatusCode

viewModelScope.launch {
    try {
        val result = client.someOperation()
        // Handle success
    } catch (e: HzPlatformSdkException) {
        // Common codes (0-6, 1001-1005) have the same value in every <Feature>StatusCode enum; use your own package's enum
        when (e.code) {
            LeaderboardsStatusCode.NotInitialized.value -> { /* call connect() first */ }
            LeaderboardsStatusCode.EntitlementFailure.value -> { /* invalid app ID or missing entitlement */ }
            LeaderboardsStatusCode.NetworkUnavailable.value, 18 -> { /* show offline message; 18: HzOS v208+, no SDK 0.2.2 constant */ }
            else -> { /* Log and show generic error */ }
        }
    }
}
```

### Parallel Operations

When loading data from multiple PSDK packages:

```kotlin
viewModelScope.launch {
    try {
        val (user, achievements) = coroutineScope {
            val userDeferred = async { users.getLoggedInUser() }
            val achievDeferred = async { achievements.getAllProgress(this@coroutineScope).collectAll() }
            userDeferred.await() to achievDeferred.await()
        }
        // Both loaded successfully
    } catch (e: HzPlatformSdkException) {
        // Handle failure from the suspend call
    } catch (e: PageFetchException) {
        // Handle failure from the paged call; package exception is e.cause
    }
}
```

## Dependency Injection (Hilt)

If the project uses Hilt, provide PSDK clients via modules:

```kotlin
@Module
@InstallIn(SingletonComponent::class)
object PsdkModule {
    @Provides
    @Singleton
    fun provideLeaderboards(): Leaderboards = Leaderboards()

    @Provides
    @Singleton
    fun provideAchievements(): Achievements = Achievements()
}
```

Then inject into ViewModels:

```kotlin
@HiltViewModel
class GameViewModel @Inject constructor(
    private val leaderboards: Leaderboards,
    private val achievements: Achievements,
) : ViewModel() {
    // ...
}
```

**Note:** PSDK clients are lightweight — `@Singleton` is optional but avoids repeated allocation.

## Compose UI Integration

Collect ViewModel state in Composable functions:

```kotlin
@Composable
fun LeaderboardScreen(viewModel: LeaderboardViewModel = hiltViewModel()) {
    val scores by viewModel.scores.collectAsStateWithLifecycle()
    val error by viewModel.error.collectAsStateWithLifecycle()

    if (error != null) {
        Text("Error: $error", color = MaterialTheme.colorScheme.error)
    } else {
        LazyColumn {
            items(scores) { entry ->
                LeaderboardRow(entry)
            }
        }
    }
}
```

Use `collectAsStateWithLifecycle()` (from `androidx.lifecycle.compose`) to lifecycle-aware collect flows.

## Entitlement Failure Pattern

No entitlement API in SDK 0.2.2; see [common-setup.md](common-setup.md).

Handle `<Feature>StatusCode.EntitlementFailure.value` in every `catch (e: HzPlatformSdkException)`, and in every `catch (e: PageFetchException)` via `(e.cause as? HzPlatformSdkException)?.code`, as a failure of that call. Do not track "entitled until a call returns `EntitlementFailure`": that state is not an entitlement check.
