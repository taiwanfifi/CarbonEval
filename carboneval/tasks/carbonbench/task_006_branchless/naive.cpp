#include <iostream>
#include <random>
int main() {
    const int N = 50000000;
    const int THRESHOLD = 500;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, 1000);
    int* data = new int[N];
    for (int i = 0; i < N; i++) data[i] = dist(gen);
    // Conditional sum with branch on random data = mispredictions
    long long sum = 0;
    for (int i = 0; i < N; i++) {
        if (data[i] > THRESHOLD) sum += data[i];
    }
    std::cout << sum << std::endl;
    delete[] data;
    return 0;
}
