#include <iostream>
#include <vector>
#include <algorithm>
#include <iomanip>
#include <random>
struct Record { int id; double score; char name[200]; };
int main() {
    const int N = 500000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_real_distribution<double> dist(0.0, 100.0);
    std::vector<Record> recs(N);
    for (int i = 0; i < N; i++) {
        recs[i].id = i;
        recs[i].score = dist(gen);
    }
    // Direct sort: moves 216-byte structs around (expensive)
    std::sort(recs.begin(), recs.end(), [](const Record& a, const Record& b){ return a.score < b.score; });
    std::cout << std::fixed << std::setprecision(6);
    std::cout << recs[0].score << " " << recs[N-1].score << std::endl;
    return 0;
}
