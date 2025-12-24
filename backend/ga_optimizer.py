"""
Genetic Algorithm Optimizer
Evolves optimal task scheduling and robot assignments
"""

import random
import copy

class GeneticAlgorithm:
    def __init__(self, population_size=30, generations=50, mutation_rate=0.2, crossover_rate=0.8):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.set_strategy('balanced')
        
    def set_strategy(self, strategy='balanced'):
        """Set weights based on strategy"""
        if strategy == 'urgent':
            self.current_weights = {
                'priority': {'high': 1000, 'medium': 200, 'low': 50},
                'distance_penalty': 2,
                'battery_penalty': 0.5
            }
        elif strategy == 'battery':
            self.current_weights = {
                'priority': {'high': 50, 'medium': 30, 'low': 10},
                'distance_penalty': 10, # Heavy penalty for travel
                'battery_penalty': 5    # Heavy penalty for usage
            }
        else: # balanced
            self.current_weights = {
                'priority': {'high': 60, 'medium': 40, 'low': 20},
                'distance_penalty': 5,
                'battery_penalty': 1
            }


    def create_chromosome(self, feasible_assignments):
        """
        Create a valid assignment schedule (chromosome)
        Chromosome represents a complete assignment plan
        """
        assigned_tasks = set()
        assigned_robots = set()
        chromosome = []
        
        # Sort by score (priority - penalties) based on current strategy
        # This ensures initialization respects the strategy (e.g. balanced prefers closer tasks)
        weights = self.current_weights
        
        def calculate_assignment_score(assignment):
            score = weights['priority'].get(assignment['priority'], 0)
            score -= assignment['distance'] * weights['distance_penalty']
            score -= assignment['batteryNeeded'] * weights['battery_penalty']
            return score
            
        sorted_assignments = sorted(
            feasible_assignments,
            key=calculate_assignment_score,
            reverse=True
        )
        
        # Build chromosome ensuring no conflicts
        for assignment in sorted_assignments:
            if assignment['task'] not in assigned_tasks and assignment['robot'] not in assigned_robots:
                chromosome.append(assignment)
                assigned_tasks.add(assignment['task'])
                assigned_robots.add(assignment['robot'])
        
        return chromosome

    def fitness(self, chromosome):
        """
        Calculate fitness score using current strategy weights
        """
        if not chromosome:
            return 0
        
        score = 0
        weights = self.current_weights
        
        for assignment in chromosome:
            # Priority bonus
            score += weights['priority'].get(assignment['priority'], 0)
            
            # Distance penalty
            score -= assignment['distance'] * weights['distance_penalty']
            
            # Battery usage penalty
            score -= assignment['batteryNeeded'] * weights['battery_penalty']
        
        return score
    
    def selection(self, population_with_fitness):
        """
        Tournament selection - select better individuals
        """
        tournament_size = 3
        tournament = random.sample(population_with_fitness, min(tournament_size, len(population_with_fitness)))
        winner = max(tournament, key=lambda x: x[1])
        return winner[0]
    
    def crossover(self, parent1, parent2):
        """
        Single-point crossover
        Combine two parents to create offspring
        """
        if not parent1 or not parent2:
            return parent1 or parent2
        
        if random.random() > self.crossover_rate:
            return parent1
        
        split_point = len(parent1) // 2
        
        child = parent1[:split_point].copy()
        
        # Add genes from parent2 that don't conflict
        used_robots = {a['robot'] for a in child}
        used_tasks = {a['task'] for a in child}
        
        for gene in parent2:
            if gene['robot'] not in used_robots and gene['task'] not in used_tasks:
                child.append(gene)
                used_robots.add(gene['robot'])
                used_tasks.add(gene['task'])
        
        return child
    
    def mutate(self, chromosome, feasible_assignments):
        """
        Mutation operator - randomly modify chromosome
        Helps explore solution space
        """
        if random.random() < self.mutation_rate and chromosome:
            mutation_type = random.choice(['remove', 'add', 'swap'])
            
            if mutation_type == 'remove' and chromosome:
                # Remove a random assignment
                chromosome.pop(random.randint(0, len(chromosome) - 1))
            
            elif mutation_type == 'add':
                # Try to add a new valid assignment
                used_robots = {a['robot'] for a in chromosome}
                used_tasks = {a['task'] for a in chromosome}
                
                candidates = [
                    a for a in feasible_assignments
                    if a['robot'] not in used_robots and a['task'] not in used_tasks
                ]
                
                if candidates:
                    chromosome.append(random.choice(candidates))
            
            elif mutation_type == 'swap' and len(chromosome) > 1:
                # Swap two assignments
                idx1, idx2 = random.sample(range(len(chromosome)), 2)
                chromosome[idx1], chromosome[idx2] = chromosome[idx2], chromosome[idx1]
        
        return chromosome
    
    def optimize(self, feasible_assignments, robots, tasks, strategy='balanced'):
        """
        Run genetic algorithm optimization
        
        Process:
        1. Initialize population
        2. Evaluate fitness
        3. Selection
        4. Crossover
        5. Mutation
        6. Repeat for N generations
        """
        if not feasible_assignments:
            return []
        
        print(f"GA: Starting with {len(feasible_assignments)} feasible assignments (Strategy: {strategy})")
        self.set_strategy(strategy)
        
        # Initialize population
        population = [
            self.create_chromosome(feasible_assignments)
            for _ in range(self.population_size)
        ]
        
        best_fitness_history = []
        
        # Evolution loop
        for generation in range(self.generations):
            # Evaluate fitness
            population_with_fitness = [
                (chromosome, self.fitness(chromosome))
                for chromosome in population
            ]
            
            # Sort by fitness
            population_with_fitness.sort(key=lambda x: x[1], reverse=True)
            
            # Track best fitness
            best_fitness = population_with_fitness[0][1]
            best_fitness_history.append(best_fitness)
            
            if generation % 10 == 0:
                print(f"GA Generation {generation}: Best fitness = {best_fitness:.2f}")
            
            # Elitism - keep top performers
            elite_count = max(2, self.population_size // 10)
            new_population = [chrom for chrom, fit in population_with_fitness[:elite_count]]
            
            # Create new generation
            while len(new_population) < self.population_size:
                # Selection
                parent1 = self.selection(population_with_fitness)
                parent2 = self.selection(population_with_fitness)
                
                # Crossover
                child = self.crossover(parent1, parent2)
                
                # Mutation
                child = self.mutate(child, feasible_assignments)
                
                new_population.append(child)
            
            population = new_population
        
        # Return best solution
        final_population_with_fitness = [
            (chromosome, self.fitness(chromosome))
            for chromosome in population
        ]
        
        best = max(final_population_with_fitness, key=lambda x: x[1])
        
        print(f"GA: Optimization complete. Final fitness = {best[1]:.2f}")
        print(f"GA: Assigned {len(best[0])} tasks")
        
        return best[0]
    
    def get_statistics(self):
        """Return GA configuration statistics"""
        return {
            'population_size': self.population_size,
            'generations': self.generations,
            'mutation_rate': self.mutation_rate,
            'crossover_rate': self.crossover_rate
        }