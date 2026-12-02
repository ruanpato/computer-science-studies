#include "experiment.hpp"

#include "reference.hpp"

#include <algorithm>
#include <atomic>
#include <exception>
#include <map>
#include <optional>
#include <sstream>
#include <thread>

std::vector<Result> run_all(const std::vector<Job> &jobs, int threads) {
    std::vector<Result> results(jobs.size());
    std::vector<std::exception_ptr> errors(jobs.size());
    std::atomic<std::size_t> next{0};
    const auto work = [&] {
        for (std::size_t i = next++; i < jobs.size(); i = next++) {
            const Job &job = jobs[i];
            try {
                results[i] = run(*job.technique, *job.instance, job.seed, job.budget, job.settings);
            } catch (...) {
                errors[i] = std::current_exception();
            }
        }
    };
    std::size_t count = threads > 0 ? threads : std::max(1u, std::thread::hardware_concurrency());
    count = std::min(count, jobs.size());
    std::vector<std::thread> workers;
    for (std::size_t i = 0; i < count; i++)
        workers.emplace_back(work);
    for (std::thread &worker : workers)
        worker.join();
    for (const std::exception_ptr &error : errors) {
        if (error)
            std::rethrow_exception(error);
    }
    return results;
}

double median(std::vector<double> values) {
    if (values.empty())
        throw std::invalid_argument("the median of no numbers");
    std::sort(values.begin(), values.end());
    const std::size_t half = values.size() / 2;
    return values.size() % 2 == 1 ? values[half] : (values[half - 1] + values[half]) / 2;
}

double gap(double length, double reference) {
    return reference == 0 ? 0 : 100 * (length - reference) / reference;
}

std::string runs_csv(const std::vector<Job> &jobs, const std::vector<Result> &results) {
    std::map<const Instance *, std::optional<Reference>> references;
    std::ostringstream out;
    out << "instance,cities,technique,seed,budget,reads,candidates,cost,reference,reference_from\n";
    for (std::size_t i = 0; i < jobs.size(); i++) {
        const Job &job = jobs[i];
        if (references.count(job.instance) == 0)
            references[job.instance] = known_optimum(*job.instance);
        const std::optional<Reference> &reference = references[job.instance];
        out << job.instance->name << "," << job.instance->cities() << "," << job.technique->name << ","
            << job.seed << "," << job.budget << "," << results[i].reads << "," << results[i].candidates << ","
            << results[i].cost << ",";
        if (reference)
            out << reference->length << "," << reference->source;
        else
            out << ",";
        out << "\n";
    }
    return out.str();
}

std::string curves_csv(const std::vector<Job> &jobs, const std::vector<Result> &results, int parts) {
    std::ostringstream out;
    out << "instance,technique,seed,budget_used,cost\n";
    for (std::size_t i = 0; i < jobs.size(); i++) {
        const Job &job = jobs[i];
        const std::int64_t n = job.instance->cities();
        for (int part = 1; part <= parts; part++) {
            const std::int64_t reads = job.budget * part / parts * n + job.budget * part % parts * n / parts;
            const std::int64_t cost = results[i].cost_after(reads);
            out << job.instance->name << "," << job.technique->name << "," << job.seed << ","
                << static_cast<double>(part) / parts << ",";
            if (cost >= 0)
                out << cost; // empty while there is no tour yet
            out << "\n";
        }
    }
    return out.str();
}
