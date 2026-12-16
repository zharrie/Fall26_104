# In the class ProjectManager, define a display() method to override the Job class's display() method and:
# Output "Job title: Project Manager".
# Call the Job class's display() method.

class Job:
    def __init__(self):
        self.start_year = 0
        self.level = 0

    def set_start_year(self, start_year_value):
        self.start_year = start_year_value

    def set_level(self, level_value):
        self.level = level_value

    def display(self):
        print(f"Start year: {self.start_year}, Level: {self.level}")


class ProjectManager(Job):
    def __init__(self):
        Job.__init__(self)

    def display(self):
        print("Job title: Project Manager")
        super().display()


start_year_value = int(input())
level_value = int(input())

job_applied = ProjectManager()
job_applied.set_start_year(start_year_value)
job_applied.set_level(level_value)
job_applied.display()