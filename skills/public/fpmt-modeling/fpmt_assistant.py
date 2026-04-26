# FPMT Modeling Assistant - Main Entry Point

"""
FPMT (Feature Parameter Modeling Text) Assistant

This module provides the main interface for the FPMT modeling assistant,
coordinating between DeerFlow and the specialized FPMT modeling modules.

The assistant enables natural language interaction to generate complete
structural engineering models in FPMT format.
"""

import json
from typing import Dict, List, Any, Optional
from pathlib import Path

# Import the coordinator module
try:
    from .modules.coordinator import FPMTCoordinator
except ImportError:
    # Fallback for direct execution
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))
    from modules.coordinator import FPMTCoordinator


class FPMTAssistant:
    """
    FPMT Modeling Assistant
    
    This class serves as the main entry point for the FPMT modeling system,
    providing a clean API that integrates with DeerFlow's agent framework.
    
    Key Features:
    - Natural language processing for structural engineering requests
    - Modular design supporting materials, sections, components, loads, and solvers
    - Incremental updates with dependency management
    - Comprehensive validation and error handling
    - Chinese-language support optimized for engineering workflows
    """
    
    def __init__(self):
        """Initialize the FPMT Assistant"""
        self.coordinator = FPMTCoordinator()
        self.is_initialized = False
        
    def initialize(self, project_name: str, description: str = "") -> Dict[str, Any]:
        """
        Initialize a new FPMT modeling project
        
        Args:
            project_name: Name of the engineering project
            description: Optional project description
            
        Returns:
            Dictionary containing initialization results
        """
        try:
            result = self.coordinator.initialize_project(project_name, description)
            
            if result['success']:
                self.is_initialized = True
                result['assistant_status'] = 'initialized'
                result['available_modules'] = self.coordinator.get_available_modules()
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Initialization failed: {str(e)}",
                'assistant_status': 'error'
            }
    
    def process_request(self, request: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process natural language request for FPMT model generation
        
        Args:
            request: Natural language description of modeling requirements
            context: Optional additional context for the request
            
        Returns:
            Dictionary containing processing results and model status
        """
        if not self.is_initialized:
            return {
                'success': False,
                'error': 'Assistant not initialized. Call initialize() first.',
                'assistant_status': 'uninitialized'
            }
        
        try:
            # Process the request through the coordinator
            result = self.coordinator.process_natural_language_request(request)
            
            # Enhance result with assistant metadata
            if result['success']:
                result['assistant_status'] = 'processing_complete'
                result['model_summary'] = self.coordinator.generate_model_summary()
            else:
                result['assistant_status'] = 'processing_failed'
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Request processing failed: {str(e)}",
                'assistant_status': 'error'
            }
    
    def get_model_status(self) -> Dict[str, Any]:
        """
        Get current model status and summary
        
        Returns:
            Dictionary containing current model information
        """
        if not self.is_initialized:
            return {
                'status': 'uninitialized',
                'message': 'Assistant not initialized'
            }
        
        try:
            model_summary = self.coordinator.generate_model_summary()
            return {
                'status': 'active',
                'project_name': model_summary.get('project_name'),
                'module_counts': model_summary.get('module_counts', {}),
                'validation_status': model_summary.get('validation_status'),
                'last_modified': model_summary.get('last_modified'),
                'file_path': model_summary.get('file_path')
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Status check failed: {str(e)}"
            }
    
    def validate_model(self) -> Dict[str, Any]:
        """
        Validate current model for consistency and engineering safety
        
        Returns:
            Dictionary containing validation results
        """
        if not self.is_initialized:
            return {
                'valid': False,
                'errors': ['Assistant not initialized'],
                'warnings': []
            }
        
        try:
            validation_result = self.coordinator._validate_complete_model()
            
            return {
                'valid': validation_result['is_valid'],
                'errors': validation_result['errors'],
                'warnings': []  # Could be extended with warning detection
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f"Validation failed: {str(e)}"],
                'warnings': []
            }
    
    def export_fpmt(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Export current model to FPMT file format
        
        Args:
            output_path: Optional custom output path (uses default if not provided)
            
        Returns:
            Dictionary containing export results
        """
        if not self.is_initialized:
            return {
                'success': False,
                'error': 'Assistant not initialized'
            }
        
        try:
            # Save to default location if no path specified
            if output_path is None:
                output_path = self.coordinator._save_fpmt_file()
            
            # Ensure the file exists and read it back to verify
            if output_path and Path(output_path).exists():
                with open(output_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return {
                    'success': True,
                    'output_path': output_path,
                    'size_bytes': len(content),
                    'lines': len(content.split('\n'))
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to export FPMT file'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f"Export failed: {str(e)}"
            }
    
    def get_module_info(self) -> Dict[str, Any]:
        """
        Get information about available modeling modules
        
        Returns:
            Dictionary containing module descriptions and capabilities
        """
        if not self.is_initialized:
            return {
                'initialized': False,
                'modules': {}
            }
        
        try:
            modules = self.coordinator.get_available_modules()
            
            return {
                'initialized': True,
                'modules': modules,
                'total_modules': len(modules),
                'description': 'FPMT Modeling Assistant - Modular structural engineering analysis'
            }
            
        except Exception as e:
            return {
                'initialized': False,
                'modules': {},
                'error': str(e)
            }
    
    def reset_model(self) -> Dict[str, Any]:
        """
        Reset current model to initial state
        
        Returns:
            Dictionary containing reset results
        """
        try:
            # Reset coordinator state
            self.coordinator.__init__()
            self.is_initialized = False
            
            return {
                'success': True,
                'message': 'Model reset successfully',
                'status': 'reset'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Reset failed: {str(e)}",
                'status': 'error'
            }


# Convenience functions for easy integration

def create_fpmt_assistant() -> FPMTAssistant:
    """
    Factory function to create a new FPMT Assistant instance
    
    Returns:
        New FPMTAssistant instance
    """
    return FPMTAssistant()


def initialize_project(assistant: FPMTAssistant, project_name: str, description: str = "") -> Dict[str, Any]:
    """
    Initialize a project using the given assistant
    
    Args:
        assistant: FPMTAssistant instance
        project_name: Project name
        description: Optional description
        
    Returns:
        Initialization results
    """
    return assistant.initialize(project_name, description)


def process_modeling_request(assistant: FPMTAssistant, request: str) -> Dict[str, Any]:
    """
    Process a modeling request using the given assistant
    
    Args:
        assistant: FPMTAssistant instance
        request: Natural language modeling request
        
    Returns:
        Processing results
    """
    return assistant.process_request(request)


# Example usage and testing

if __name__ == "__main__":
    # Example of how to use the FPMT Assistant
    print("FPMT Modeling Assistant - Example Usage")
    print("=" * 50)
    
    # Create assistant
    assistant = create_fpmt_assistant()
    
    # Initialize project
    init_result = initialize_project(assistant, "钢框架结构", "办公楼主体结构设计")
    print(f"Initialization: {init_result}")
    
    # Process modeling request
    request = "创建一个钢框架结构，使用Q345钢材和IPE300梁截面，恒载2.0kN/m²，活载3.0kN/m²"
    process_result = process_modeling_request(assistant, request)
    print(f"Processing: {process_result}")
    
    # Check model status
    status = assistant.get_model_status()
    print(f"Model Status: {status}")
    
    # Validate model
    validation = assistant.validate_model()
    print(f"Validation: {validation}")
    
    # Export FPMT
    export_result = assistant.export_fpmt()
    print(f"Export: {export_result}")