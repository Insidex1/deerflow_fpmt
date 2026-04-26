*UNIT, system=SI_m
*SEQUENCES
	*SEQUENCE, name=ForcedDisp_x, type=USER
		0, 0.004653
		0.39, 0.153488
		0.98, -0.17236
		1.76, 0.27422
		2.94, -0.24718
		4.31, 0.3482
		5.88, -0.3501
		8.04, 0.459187
		10.2, -0.46258
		12.55, 0.570029
		15.29, -0.57521
		18.63, 0.680578
		21.57, -0.66945
		25.29, 0.753791
		29.22, -0.80116
		33.33, 0.854669
		37.84, -0.87722
		42.55, 0.955328
		47.45, -1
		50, 0
*MATERIALS
	*MATERIAL, name=steel
		*BEHAVIOR, type=DENS
			7850
		*BEHAVIOR, type=BILH
			LE, 2.1e+11, 0.3
			NONH, 4e+08
	*MATERIAL, name=concrete
		*BEHAVIOR, type=DENS
			2200
		*BEHAVIOR, type=CONCRETE02
			COMP, -3.605e+07, -0.00173, -1.803e+07, -0.00365, 0.5
			TENS, 3.22e+06, 3.25e+09
*SECTIONS
	*SECTION, family=BEAM, name=Section_1, type=COMPOSITE
		*REGION, type=RECT
			NU, 0.5
			MATERIAL, concrete
			SHAPE, 0.25, 0.25
			INTPOINT, 5, 5
			PRESTRESS, 0
		*REGION, type=FIBER
			NU, 0.5
			MATERIAL, steel
			*FIBERS
				0.1, 0.1, 0.000381
				0.1, -0.1, 0.000381
				-0.1, 0.1, 0.000381
				-0.1, -0.1, 0.000381
*ELEMENTS
	*ELEMENT, family=Beam, name=FIBERBEAM2_1, type=FIBERBEAM2
		*BEHAVIOR, type=ERASED
			0
*STEPS
	*STEP, name=Step_initial, type=INITIAL
	*STEP, name=Step_1, type=GENERAL
		*PARAM, type=Time_Step_Control
			TIME, 1, OFF, 5e-05
			CHECK, ON, 100
		*PARAM, type=Damping_Control
			DAMP, ON, 10, 0
		*PARAM, type=MassScaling_Control
			DISABLE
		*PARAM, type=Output_Control
			BYFRAME, 100
			OUTPUT, UT, S, E, TF, RF
	*STEP, name=Step_2, type=GENERAL
		*PARAM, type=Time_Step_Control
			TIME, 50, OFF, 5e-05
			CHECK, ON, 1000
		*PARAM, type=Damping_Control
			DAMP, ON, 10, 0
		*PARAM, type=MassScaling_Control
			DISABLE
		*PARAM, type=Output_Control
			BYFRAME, 1000
			OUTPUT, UT, TF, RF
*COMPONENTS
	*COMPONENT, name=组件2
		*PARTICLE
			0, 0, 0, 0
			1, 0, 0, 2.2
			2, 0, 0, 0.44
			3, 0, 0, 0.88
			4, 0, 0, 1.32
			5, 0, 0, 1.76
		*ELEMENT, elemtypename=FIBERBEAM2_1
			0, 0, 2
			1, 2, 3
			2, 3, 4
			3, 4, 5
			4, 5, 1
		*SETSECTION
			SET, AssignmentLINE14, Section_1
		*SETORIENTATION
		*SET, internal=1, name=AssignmentLINE14, type=MESH_PARTICLE
			4, 5, 2, 3, 0, 1
		*SET, internal=1, name=AssignmentLINE14, type=MESH_ELEMENT
			4, 2, 3, 0, 1
*ASSEMBLY
	*COMPONENTINSTANCE, component=组件2, name=组件2-1
		*TRANSFORM
			1, 0, 0, 0
			0, 1, 0, 0
			0, 0, 1, 0
	*SET, internal=0, name=objectset16, type=MESH_PARTICLE
		组件2-1, 0
	*SET, internal=0, name=objectset17, type=MESH_PARTICLE
		组件2-1, 1
*ENGELEMENTS
*PARTIADDPROPS
*COORDINATES
*FUNCTIONS
*FRACTURES
*LOADS
	*LOAD, end_step=NULL, name=CF_2, start_step=Step_initial, type=CF
		SET, objectset17
		VALUE, 0, 0, -240000, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
*BOUNDARYS
	*BOUNDARY, end_step=NULL, name=D_4, start_step=Step_initial, type=D
		SET, objectset16
		VALUE, 0, 0, 0, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
	*BOUNDARY, end_step=NULL, name=D_5, start_step=Step_2, type=D
		SET, objectset17
		VALUE, 0.048, , , , , 
		AMPLITUDE, ForcedDisp_x
		COR, Global
*CONSTRAINTS
